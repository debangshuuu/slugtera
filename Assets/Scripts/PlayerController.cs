using UnityEngine;

public class PlayerController : MonoBehaviour
{
    [Header("Movement")]
    public float moveSpeed = 5f;
    public float jumpForce = 10f;

    [Header("Shooting")]
    public GameObject slugPrefab;
    public Transform firePoint;
    public float fireRate = 0.3f;

    [Header("Stats")]
    public int health = 3;
    public bool isPoweredUp = false;

    private Rigidbody2D rb;
    private bool isGrounded;
    private float nextFireTime;
    private SpriteRenderer sr;

    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        sr = GetComponent<SpriteRenderer>();
    }

    void Update()
    {
        Move();
        Jump();
        Shoot();
    }

    void Move()
    {
        float x = Input.GetAxisRaw("Horizontal");
        rb.velocity = new Vector2(x * moveSpeed, rb.velocity.y);

        // Flip sprite
        if (x > 0) sr.flipX = false;
        if (x < 0) sr.flipX = true;
    }

    void Jump()
    {
        if (Input.GetKeyDown(KeyCode.Space) && isGrounded)
        {
            rb.velocity = new Vector2(rb.velocity.x, jumpForce);
        }
    }

    void Shoot()
    {
        if (Input.GetMouseButton(0) && Time.time >= nextFireTime)
        {
            nextFireTime = Time.time + fireRate;

            // Aim toward mouse
            Vector3 mousePos = Camera.main.ScreenToWorldPoint(Input.mousePosition);
            Vector2 direction = (mousePos - firePoint.position).normalized;

            GameObject slug = Instantiate(slugPrefab, firePoint.position, Quaternion.identity);
            slug.GetComponent<SlugProjectile>().SetDirection(direction, isPoweredUp);
        }
    }

    void OnCollisionEnter2D(Collision2D col)
    {
        if (col.gameObject.CompareTag("Ground"))
            isGrounded = true;

        if (col.gameObject.CompareTag("Enemy"))
        {
            TakeDamage(1);
        }
    }

    void OnCollisionExit2D(Collision2D col)
    {
        if (col.gameObject.CompareTag("Ground"))
            isGrounded = false;
    }

    public void TakeDamage(int dmg)
    {
        health -= dmg;
        GameManager.instance.UpdateHealth(health);
        if (health <= 0) GameManager.instance.GameOver();
    }

    public void PowerUp()
    {
        isPoweredUp = true;
        Invoke("RemovePowerUp", 8f); // lasts 8 seconds
    }

    void RemovePowerUp() => isPoweredUp = false;
}
