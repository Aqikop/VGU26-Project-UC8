using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Std;

/// <summary>
/// Week 13 Step 7: logs contact and clearance between belt items and the gripper / wrist on /uc8/contact.
/// Everything is compared as world axis-aligned boxes: exact for the item and for the gripper pointing
/// down and square to the belt (the pick pose), conservative otherwise. Creates itself on Play.
/// </summary>
public class ContactLogger : MonoBehaviour
{
    private const string Topic = "/uc8/contact";
    // gripper size: across the fingers, along the tool, depth
    private const float Width = 0.112f, Length = 0.072f, Depth = 0.075f;

    private ROSConnection ros;
    private ItemSpawner spawner;
    private ObstacleViewer viewer;
    private Transform tool, left, right;
    private Collider[] wrist = new Collider[0];
    private readonly Dictionary<string, (float gap, string part)> worst = new Dictionary<string, (float, string)>();
    private float nextPublish;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        new GameObject("ContactLogger").AddComponent<ContactLogger>();
    }

    private void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<StringMsg>(Topic);
    }

    // the claw is built a moment after Play, so keep looking until it is there
    private bool Ready()
    {
        if (tool != null) return true;
        UR10eController arm = FindObjectOfType<UR10eController>();
        spawner = FindObjectOfType<ItemSpawner>();
        viewer = FindObjectOfType<ObstacleViewer>();
        if (arm == null || spawner == null || viewer == null) return false;

        Transform found = null, upperArm = null;
        foreach (Transform t in arm.transform.root.GetComponentsInChildren<Transform>())
        {
            if (t.name == "LeftFingerCarriage") left = t;
            if (t.name == "RightFingerCarriage") right = t;
            if (t.name == "upper_arm_link") upperArm = t;
        }
        if (left != null && right != null) found = left.parent.parent; // carriage -> VisualClaw -> tool0
        if (found == null || upperArm == null) return false;

        tool = found;
        wrist = upperArm.GetComponentsInChildren<Collider>();
        foreach (Collider c in wrist)
            Debug.Log($"[ContactLogger] arm collider on {LinkName(c.transform)}");
        return true;
    }

    private void FixedUpdate()
    {
        if (!Ready()) return;

        Vector3 mid = (left.position + right.position) / 2f;
        Vector3 down = (mid - tool.position).normalized;
        Vector3 across = (right.position - left.position).normalized;
        Vector3 depth = Vector3.Cross(down, across).normalized;
        Bounds gripper = new Bounds(tool.position + down * (Length / 2f),
            Abs(across) * Width + Abs(down) * Length + Abs(depth) * Depth);

        var all = new List<(string id, GameObject box)>(spawner.Items);
        all.AddRange(viewer.Items);
        foreach (var item in all)
        {
            Bounds box = item.box.GetComponent<Renderer>().bounds;
            Check(item.id, box, gripper, "gripper");
            foreach (Collider c in wrist)
            {
                if (c == null || !c.enabled || c.GetComponentInParent<SortableObject>() != null) continue;
                CheckShape(item.id, box, c, LinkName(c.transform));
            }
            // a carried cube hits items too
            foreach (SortableObject cube in tool.GetComponentsInChildren<SortableObject>())
                Check(item.id, box, cube.GetComponent<Renderer>().bounds, "cube");
        }

        if (Time.time < nextPublish) return;
        nextPublish = Time.time + 0.1f;
        foreach (var entry in worst)
        {
            // InvariantCulture: a comma decimal separator would break the JSON
            string json = string.Format(CultureInfo.InvariantCulture,
                "{{\"t_unity\":{0:F3},\"item_id\":\"{1}\",\"in_contact\":{2},\"min_clearance_m\":{3:F4},\"part\":\"{4}\"}}",
                Time.timeAsDouble, entry.Key, entry.Value.gap <= 0f ? "true" : "false", entry.Value.gap, entry.Value.part);
            ros.Publish(Topic, new StringMsg { data = json });
        }
        worst.Clear();
    }

    // keeps the smallest gap per item since the last message
    private void Check(string id, Bounds item, Bounds part, string name)
    {
        Vector3 d = Abs(item.center - part.center) - item.extents - part.extents;
        float gap = Vector3.Max(d, Vector3.zero).magnitude;
        if (!worst.TryGetValue(id, out var best) || gap < best.gap) worst[id] = (gap, name);
    }

    // Real link shape, not its world box: a tilted forearm's box is mostly empty air.
    // Bouncing the closest point between two convex shapes converges on the gap.
    private void CheckShape(string id, Bounds item, Collider link, string name)
    {
        if (link is MeshCollider mesh && !mesh.convex) { Check(id, item, link.bounds, name); return; }
        Vector3 onItem = item.center, onLink = onItem;
        for (int i = 0; i < 8; i++)
        {
            onLink = link.ClosestPoint(onItem);
            onItem = item.ClosestPoint(onLink);
        }
        float gap = Vector3.Distance(onLink, onItem);
        if (gap < 0.001f) gap = 0f;
        if (!worst.TryGetValue(id, out var best) || gap < best.gap) worst[id] = (gap, name);
    }

    private static string LinkName(Transform t)
    {
        while (t != null && !t.name.EndsWith("_link")) t = t.parent;
        return t != null ? t.name : "arm";
    }

    private static Vector3 Abs(Vector3 v) => new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));
}
