using UnityEngine;

public class OrbVisual : MonoBehaviour
{
    public float orbSize = 2.4f;
    public float bobHeight = 0.35f;
    public float bobSpeed = 2f;
    public float pulseAmount = 0.08f;
    public float rotationSpeed = 70f;

    private string orbId;
    private string bonusType;
    private Transform visualRoot;
    private Renderer orbRenderer;
    private float animationOffset;

    public void ApplyOrb(OrbInfo orbInfo)
    {
        // TODO Cours 4:
        // 1. Sauve l'id et le bonusType dans les variables de la classe.
        // 2. Calcule animationOffset avec le hash du id.
        // 3. Place l'orbe dans la scene avec x, y et z.
        // 4. Renomme l'objet puis appelle UpdateOrbColor.
    }

    private void Update()
    {
        if (visualRoot == null)
        {
            return;
        }

        float timeValue = Time.time + animationOffset;
        float bobOffset = Mathf.Sin(timeValue * bobSpeed) * bobHeight;
        float pulseScale = 1f + Mathf.Sin(timeValue * 4f) * pulseAmount;

        visualRoot.localPosition = Vector3.up * bobOffset;
        visualRoot.localRotation *= Quaternion.Euler(0f, rotationSpeed * Time.deltaTime, 0f);
        visualRoot.localScale = Vector3.one * orbSize * pulseScale;
    }

    private void EnsureVisual()
    {
        if (visualRoot != null)
        {
            return;
        }

        GameObject orbObject = GameObject.CreatePrimitive(PrimitiveType.Sphere);
        orbObject.name = "Orb Sphere";
        orbObject.transform.SetParent(transform, false);

        Collider orbCollider = orbObject.GetComponent<Collider>();

        if (orbCollider != null)
        {
            Destroy(orbCollider);
        }

        visualRoot = orbObject.transform;
        orbRenderer = orbObject.GetComponent<Renderer>();

        if (orbRenderer != null)
        {
            orbRenderer.material = CreateOrbMaterial(GetColorForBonus(bonusType));
            orbRenderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            orbRenderer.receiveShadows = false;
        }
    }

    private void UpdateOrbColor()
    {
        if (orbRenderer == null)
        {
            return;
        }

        Color orbColor = GetColorForBonus(bonusType);
        orbRenderer.material.color = orbColor;

        if (orbRenderer.material.HasProperty("_EmissionColor"))
        {
            orbRenderer.material.SetColor("_EmissionColor", orbColor * 0.6f);
        }
    }

    private Material CreateOrbMaterial(Color orbColor)
    {
        Shader shader = Shader.Find("Standard");

        if (shader == null)
        {
            shader = Shader.Find("Sprites/Default");
        }

        Material material = new Material(shader);
        material.color = orbColor;

        if (material.HasProperty("_EmissionColor"))
        {
            material.EnableKeyword("_EMISSION");
            material.SetColor("_EmissionColor", orbColor * 0.6f);
        }

        return material;
    }

    private Color GetColorForBonus(string orbBonusType)
    {
        // TODO Cours 4:
        // 1. Fais un switch sur orbBonusType.
        // 2. Retourne une couleur pour health, energy, speed et damage.
        // 3. Garde Color.white par defaut si le type est inconnu.
        return Color.white;
    }
}
