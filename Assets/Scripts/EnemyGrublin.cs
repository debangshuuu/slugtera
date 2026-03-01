using UnityEngine;

public class EnemyGrublin : MonoBehaviour
{
    public float speed = 2f;
    public int health = 2;
    public int scoreValue = 10;

    private Transform player;

    void Start()
    {
        player = GameObject.FindGameObjectWithTag("Player").transform;
    }

    void Update()
    {
        // Walk toward player
        Vector2 dir = (player.position - transform.position).normalized;
        transform.Translate(Vector2.left * speed * Time.deltaTime);
    }

    public void TakeDamage(int dmg)
    {
        health -= dmg;
        if (health <= 0)
        {
            GameManager.instance.AddScore(scoreValue);
            Destroy(gameObject);
        }
    }
}
