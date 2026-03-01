using UnityEngine;

public class SlugCanister : MonoBehaviour
{
    void OnTriggerEnter2D(Collider2D col)
    {
        if (col.CompareTag("Player"))
        {
            col.GetComponent<PlayerController>().PowerUp();
            Destroy(gameObject);
        }
    }
}
