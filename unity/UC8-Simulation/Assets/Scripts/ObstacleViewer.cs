using System.Collections.Generic;
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using Unity.Robotics.ROSTCPConnector.ROSGeometry;
using RosMessageTypes.Moveit;
using RosMessageTypes.Shape;

/// <summary>
/// Draws the crossing obstacles ("obst_*" on /uc8/items) so ContactLogger can see them.
/// fake_obstacle.py alone decides the motion; Unity only mirrors it. No collider, like belt items.
/// Creates itself on Play.
/// </summary>
public class ObstacleViewer : MonoBehaviour
{
    private const float StaleSeconds = 1f;  // a publisher killed mid-run sends no REMOVE

    private readonly Dictionary<string, (GameObject body, float seen)> obstacles = new Dictionary<string, (GameObject, float)>();

    public IEnumerable<(string id, GameObject box)> Items
    {
        get { foreach (var o in obstacles) yield return (o.Key, o.Value.body); }
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        new GameObject("ObstacleViewer").AddComponent<ObstacleViewer>();
    }

    private void Start()
    {
        ROSConnection.GetOrCreateInstance().Subscribe<CollisionObjectMsg>("/uc8/items", OnItem);
    }

    private void OnItem(CollisionObjectMsg msg)
    {
        if (!msg.id.StartsWith("obst_")) return;
        if (msg.operation == CollisionObjectMsg.REMOVE) { Remove(msg.id); return; }

        SolidPrimitiveMsg shape = msg.primitives[0];
        GameObject body = obstacles.TryGetValue(msg.id, out var known) ? known.body : Create(msg.id, shape);
        body.transform.position = msg.primitive_poses[0].position.From<FLU>();
        obstacles[msg.id] = (body, Time.time);
    }

    private static GameObject Create(string id, SolidPrimitiveMsg shape)
    {
        double[] d = shape.dimensions;
        PrimitiveType type = PrimitiveType.Cube;
        Vector3 scale;
        if (shape.type == SolidPrimitiveMsg.CYLINDER)      // [height, radius]; Unity's is 2 high, 1 wide
        {
            type = PrimitiveType.Cylinder;
            scale = new Vector3(2f * (float)d[1], (float)d[0] / 2f, 2f * (float)d[1]);
        }
        else if (shape.type == SolidPrimitiveMsg.SPHERE)   // [radius]
        {
            type = PrimitiveType.Sphere;
            scale = Vector3.one * (2f * (float)d[0]);
        }
        else scale = new Vector3((float)d[1], (float)d[2], (float)d[0]);  // ROS x,y,z -> Unity z,x,y

        GameObject body = GameObject.CreatePrimitive(type);
        Destroy(body.GetComponent<Collider>());
        body.name = id;
        body.transform.localScale = scale;
        body.GetComponent<Renderer>().material.color = new Color(1f, 0.5f, 0f);
        return body;
    }

    private void Remove(string id)
    {
        if (!obstacles.TryGetValue(id, out var o)) return;
        Destroy(o.body);
        obstacles.Remove(id);
    }

    private void Update()
    {
        List<string> stale = null;
        foreach (var o in obstacles)
            if (Time.time - o.Value.seen > StaleSeconds) (stale ??= new List<string>()).Add(o.Key);
        if (stale != null) foreach (string id in stale) Remove(id);
    }
}
