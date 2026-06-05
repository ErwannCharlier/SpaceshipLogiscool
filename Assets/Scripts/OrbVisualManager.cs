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
        // TODO Cours 4:
        // 1. Fais la liste des anciens ids deja presents dans orbVisuals.
        // 2. Parcours les orbes recus et ignore celles qui sont nulles ou sans id.
        // 3. Cree ou recupere un OrbVisual, puis appelle ApplyOrb.
        // 4. Supprime les anciens visuels qui ne sont plus dans la nouvelle liste.
    }

    private OrbVisual GetOrCreateOrbVisual(string orbId)
    {
        // TODO Cours 4:
        // 1. Regarde si l'orbe existe deja dans le dictionnaire.
        // 2. Sinon cree un nouveau GameObject "Orb - id".
        // 3. Ajoute OrbVisual sur ce nouvel objet.
        // 4. Stocke le resultat dans orbVisuals puis retourne-le.
        return null;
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
