using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

public class GameManager : MonoBehaviour
{
    public static GameManager instance;

    [Header("UI")]
    public Text healthText;
    public Text scoreText;
    public GameObject gameOverPanel;
    public GameObject winPanel;

    private int score = 0;

    void Awake()
    {
        instance = this;
    }

    public void UpdateHealth(int h)
    {
        healthText.text = "Health: " + h;
    }

    public void AddScore(int s)
    {
        score += s;
        scoreText.text = "Score: " + score;
    }

    public void GameOver()
    {
        gameOverPanel.SetActive(true);
        Time.timeScale = 0;
    }

    public void BossDefeated()
    {
        // Load teammate's arena scene
        SceneManager.LoadScene("ArenaScene");
    }

    public void Restart()
    {
        Time.timeScale = 1;
        SceneManager.LoadScene(SceneManager.GetActiveScene().name);
    }
}
