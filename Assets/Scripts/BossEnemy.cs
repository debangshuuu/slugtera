using UnityEngine;

public class BossEnemy : MonoBehaviour
{
    public int health = 20;
    public float speed = 1.5f;
    public float chargeSpeed = 6f;
    public float chargeInterval = 4f;

    private Transform player;
    private bool isCharging = false;

    void Start()
    {
        player = GameObject.FindGameObjectWithTag("Player").transform;
        InvokeRepeating("Charge", 2f, chargeInterval);
    }

    void Update()
    {
        if (!isCharging)
        {
            // Slowly walk toward player
            transform.Translate(Vector2.left * speed * Time.deltaTime);
        }
    }

    void Charge()
    {
        isCharging = true;
        Vector2 dir = (player.position - transform.position).normalized;
        GetComponent<Rigidbody2D>().velocity = dir * chargeSpeed;
        Invoke("StopCharge", 0.6f);
    }

    void StopCharge()
    {
        isCharging = false;
        GetComponent<Rigidbody2D>().velocity = Vector2.zero;
    }

    public void TakeDamage(int dmg)
    {
        health -= dmg;
        if (health <= 0)
        {
            GameManager.instance.BossDefeated();
            Destroy(gameObject);
        }
    }
}
