using System.Collections.Generic;
using UnityEngine;

public class OrbVisualManager : MonoBehaviour
{
    [Header("References")]
    public NetworkClient networkClient;
    public Transform orbsParent;

    private readonly Dictionary<string, OrbVisual> orbVisuals = new Dictionary<string, OrbVisual>();
    private readonly List<string> orbIdsToRemove = new List<string>();

    private void Awake()
    {
        if (networkClient == null)
        {
            networkClient = GetComponent<NetworkClient>();
        }

        if (networkClient == null)
        {
            networkClient = FindFirstObjectByType<NetworkClient>();
        }

        if (orbsParent == null)
        {
            orbsParent = transform;
        }
    }

    private void OnEnable()
    {
        if (networkClient == null)
        {
            return;
        }

        networkClient.OrbsReceived += HandleOrbsReceived;
        networkClient.Disconnected += ClearOrbs;
        HandleOrbsReceived(networkClient.CurrentOrbs);
    }

    private void OnDisable()
    {
        if (networkClient == null)
        {
            return;
        }

        networkClient.OrbsReceived -= HandleOrbsReceived;
        networkClient.Disconnected -= ClearOrbs;
    }

    private void HandleOrbsReceived(OrbInfo[] orbs)
    {
        orbIdsToRemove.Clear();

        foreach (string orbId in orbVisuals.Keys)
        {
            orbIdsToRemove.Add(orbId);
        }

        if (orbs != null)
        {
            for (int i = 0; i < orbs.Length; i++)
            {
                if (orbs[i] == null || string.IsNullOrEmpty(orbs[i].id))
                {
                    continue;
                }

                OrbVisual orbVisual = GetOrCreateOrbVisual(orbs[i].id);
                orbVisual.ApplyOrb(orbs[i]);
                orbIdsToRemove.Remove(orbs[i].id);
            }
        }

        for (int i = 0; i < orbIdsToRemove.Count; i++)
        {
            RemoveOrb(orbIdsToRemove[i]);
        }
    }

    private OrbVisual GetOrCreateOrbVisual(string orbId)
    {
        if (orbVisuals.TryGetValue(orbId, out OrbVisual orbVisual) && orbVisual != null)
        {
            return orbVisual;
        }

        GameObject orbObject = new GameObject("Orb - " + orbId);
        orbObject.transform.SetParent(orbsParent, false);

        orbVisual = orbObject.AddComponent<OrbVisual>();
        orbVisuals[orbId] = orbVisual;
        return orbVisual;
    }

    private void RemoveOrb(string orbId)
    {
        if (string.IsNullOrEmpty(orbId))
        {
            return;
        }

        if (orbVisuals.TryGetValue(orbId, out OrbVisual orbVisual))
        {
            if (orbVisual != null)
            {
                Destroy(orbVisual.gameObject);
            }

            orbVisuals.Remove(orbId);
        }
    }

    private void ClearOrbs()
    {
        foreach (OrbVisual orbVisual in orbVisuals.Values)
        {
            if (orbVisual != null)
            {
                Destroy(orbVisual.gameObject);
            }
        }

        orbVisuals.Clear();
    }
}
