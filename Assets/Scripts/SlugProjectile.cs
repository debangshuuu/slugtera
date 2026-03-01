using UnityEngine;

public class SlugProjectile : MonoBehaviour
{
    public float speed = 12f;
    public float speedPowered = 20f;
    private Vector2 dir;
    private bool powered;

    public void SetDirection(Vector2 direction, bool isPowered)
    {
        dir = direction;
        powered = isPowered;
        float angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        transform.rotation = Quaternion.Euler(0, 0, angle);
        Destroy(gameObject, 3f);
    }

    void Update()
    {
        float s = powered ? speedPowered : speed;
        transform.Translate(Vector2.right * s * Time.deltaTime);
    }

    void OnTriggerEnter2D(Collider2D col)
    {
        if (col.CompareTag("Enemy"))
        {
            col.GetComponent<EnemyGrublin>()?.TakeDamage(powered ? 2 : 1);
            col.GetComponent<BossEnemy>()?.TakeDamage(powered ? 2 : 1);
            Destroy(gameObject);
        }
    }
}
