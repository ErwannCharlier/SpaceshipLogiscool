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
        if (orbInfo == null)
        {
            return;
        }

        EnsureVisual();

        orbId = orbInfo.id;
        bonusType = orbInfo.bonusType;
        animationOffset = Mathf.Abs((orbId ?? string.Empty).GetHashCode()) * 0.001f;

        transform.position = new Vector3(orbInfo.x, orbInfo.y, orbInfo.z);
        gameObject.name = "Orb - " + orbId;
        UpdateOrbColor();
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
        switch (orbBonusType)
        {
            case "health":
                return new Color(0.2f, 1f, 0.35f, 1f);

            case "energy":
                return new Color(0.2f, 0.75f, 1f, 1f);

            case "speed":
                return new Color(1f, 0.88f, 0.2f, 1f);

            case "damage":
                return new Color(1f, 0.3f, 0.2f, 1f);

            default:
                return Color.white;
        }
    }
}
