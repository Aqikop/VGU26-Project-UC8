using System.Collections.Generic;
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.ROSGeometry;
using RosMessageTypes.BuiltinInterfaces;
using RosMessageTypes.Geometry;
using RosMessageTypes.Moveit;
using RosMessageTypes.Shape;
using RosMessageTypes.Std;

/// <summary>
/// Non-target belt items, published on /uc8/items (Week 13 Step 3). No collider, Rigidbody or
/// SortableObject, so they are never picked. Creates itself on Play, no scene edit needed.
/// Off by default: tick Spawn Items on "ItemSpawner" in the Hierarchy during Play.
/// </summary>
public class ItemSpawner : MonoBehaviour
{
    public bool spawnItems = false;
    public float intervalSeconds = 12f;
    public bool intruderOnDescent = false;  // one tall item each time the arm starts its descent
    public float intruderAhead = 0.05f;     // metres upstream of the pick plane, just ahead of the cube
    public float intruderDelay = 0.30f;     // seconds after the descent starts

    // watch window: Unity x = -ROS y. shortcut: belt assumed to run along +x
    private const float StartX = -0.60f, EndX = 0.40f, BeltZ = -0.60f, BeltTop = 0.15f;
    private const string Topic = "/uc8/items";

    // (footprint side, height): low, tall, wide
    private static readonly Vector2[] Variants = { new Vector2(0.04f, 0.04f), new Vector2(0.05f, 0.08f), new Vector2(0.12f, 0.05f) };

    private readonly List<(string id, GameObject box)> items = new List<(string, GameObject)>();
    public IReadOnlyList<(string id, GameObject box)> Items => items;
    private ROSConnection ros;
    private ConveyorController conveyor;
    private int count;
    private float nextSpawn, nextPublish;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        new GameObject("ItemSpawner").AddComponent<ItemSpawner>();
    }

    private void Start()
    {
        conveyor = FindObjectOfType<ConveyorController>();
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<CollisionObjectMsg>(Topic);
        ros.Subscribe<EmptyMsg>("/uc8/descent_start", _ =>
        {
            if (!intruderOnDescent) return;
            Invoke(nameof(SpawnIntruder), intruderDelay);
        });
    }

    private void SpawnIntruder()
    {
        Spawn(Variants[1], -intruderAhead);  // tall; Unity x = -ROS y
        nextPublish = 0f;                    // publish it on the next physics step
    }

    private void FixedUpdate()
    {
        if (conveyor == null) return;
        if (!spawnItems && !intruderOnDescent) { for (int i = items.Count - 1; i >= 0; i--) Remove(i); return; }

        if (spawnItems && Time.time >= nextSpawn && SpawnClear())
        {
            Spawn(Variants[count % Variants.Length], StartX);
            nextSpawn = Time.time + intervalSeconds;
        }

        float step = conveyor.IsRunning ? conveyor.Speed * Time.fixedDeltaTime : 0f;
        for (int i = items.Count - 1; i >= 0; i--)
        {
            Transform t = items[i].box.transform;
            t.position += Vector3.right * step;
            if (t.position.x > EndX) Remove(i);
        }

        if (Time.time < nextPublish) return;
        nextPublish = Time.time + 0.1f;
        foreach (var item in items) Publish(item.id, item.box.transform, CollisionObjectMsg.ADD);
    }

    // cubes and items move at belt speed, so a gap at spawn time stays a gap
    private bool SpawnClear()
    {
        foreach (SortableObject cube in FindObjectsOfType<SortableObject>())
        {
            Vector3 p = cube.transform.position;
            if (cube.transform.parent == null && Mathf.Abs(p.x - StartX) < 0.15f && Mathf.Abs(p.z - BeltZ) < 0.25f) return false;
        }
        return true;
    }

    private void Spawn(Vector2 v, float x)
    {
        GameObject box = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Destroy(box.GetComponent<Collider>());
        box.name = "item_" + (++count);
        box.transform.localScale = new Vector3(v.x, v.y, v.x);
        box.transform.position = new Vector3(x, BeltTop + v.y / 2f, BeltZ);
        box.GetComponent<Renderer>().material.color = new Color(0.6f, 0.2f, 0.8f);
        items.Add((box.name, box));
    }

    private void Remove(int i)
    {
        Publish(items[i].id, items[i].box.transform, CollisionObjectMsg.REMOVE);
        Destroy(items[i].box);
        items.RemoveAt(i);
    }

    private void Publish(string id, Transform box, sbyte operation)
    {
        double now = Time.timeAsDouble;
        uint sec = (uint)now;
        var msg = new CollisionObjectMsg
        {
            header = new HeaderMsg { frame_id = "base_link", stamp = new TimeMsg { sec = sec, nanosec = (uint)((now - sec) * 1e9) } },
            id = id,
            operation = operation
        };
        msg.pose = new PoseMsg { orientation = new QuaternionMsg(0, 0, 0, 1) };
        if (operation == CollisionObjectMsg.ADD)
        {
            Vector3 s = box.localScale; // Unity (along, height, across) -> ROS (across, along, height)
            msg.primitives = new[] { new SolidPrimitiveMsg { type = SolidPrimitiveMsg.BOX, dimensions = new double[] { s.z, s.x, s.y } } };
            msg.primitive_poses = new[] { new PoseMsg { position = box.position.To<FLU>(), orientation = new QuaternionMsg(0, 0, 0, 1) } };
        }
        ros.Publish(Topic, msg);
    }
}
