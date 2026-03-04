# 🤖 Automatic PR Reviewer & Analyzer (Bitbucket)

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Gemini AI](https://img.shields.io/badge/AI-Powered%20by%20Gemini-orange)

An intelligent, AI-driven tool that automatically analyzes **Bitbucket Pull Requests**, provides insightful code reviews, and instantly alerts your team on Slack if critical issues are detected.

---

## 🚀 Features

*   **🧠 Smart Analysis**: Uses Google's **Gemini AI** to understand code context, logic, and security implications.
*   **⚡ Automated Reviews**: Posts constructive, formatted comments directly on your Bitbucket PRs.
*   **🛡️ Critical Issue Detection**: Specifically looks for:
    *   Security Vulnerabilities (SQLi, XSS, Hardcoded Secrets)
    *   Performance Bottlenecks
    *   Logic Errors & Race Conditions
    *   Code Quality Issues
*   **🔔 Slack Integration**: Sends real-time alerts to your Slack channel ONLY when major issues are found, reducing noise.
*   **🔄 Smart Skipping**: Automatically detects if a PR has already been reviewed to avoid duplicate comments.

---

## 🛠️ Architecture

The tool is built with a modular design for easy extensibility:

```mermaid
graph LR
    A[Bitbucket PR] --> B(Bitbucket Client)
    B --> C{Main Logic}
    C --> D[Gemini AI Client]
    D -- Analysis --> C
    C -- Code Review --> B
    C -- Critical Alert --> E[Slack Client]
```

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://bitbucket.org/yourworkspace/Automatic-PR-Review.git
    cd Automatic-PR-Review
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment:**
    Create a `.env` file in the project root and add your credentials:
    ```bash
    cp .env.example .env   # if you have an example file
    ```

    Update `.env` with:
    ```
    GEMINI_API_KEY=your_gemini_api_key
    BITBUCKET_USERNAME=your_bitbucket_username
    BITBUCKET_APP_PASSWORD=your_bitbucket_app_password
    SLACK_WEBHOOK_URL=your_slack_webhook_url
    ```

    | Variable | Description |
    |---|---|
    | `GEMINI_API_KEY` | [Get it here](https://aistudio.google.com/) |
    | `BITBUCKET_USERNAME` | Your Bitbucket account username |
    | `BITBUCKET_APP_PASSWORD` | Created in Bitbucket → **Account Settings → App passwords** (needs `pullrequest:read` and `pullrequest:write` scopes) |
    | `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL (optional) |

## 🚦 Usage

### Analyze a Specific Repo
Run the tool against any Bitbucket repository. It will scan all **OPEN** Pull Requests.

```bash
python main.py workspace/repository-name
```
*Example:* `python main.py azmatsiddique/my-project`

You can also pass a full Bitbucket URL:
```bash
python main.py https://bitbucket.org/azmatsiddique/my-project
```

### Dry Run Mode
Test the analysis without posting comments or sending alerts. Perfect for testing.

```bash
python main.py workspace/repository-name --dry-run
```

## 📂 Project Structure

*   `src/gemini_client.py`: Handles interaction with Google Gemini API.
*   `src/bitbucket_client.py`: Manages Bitbucket API calls (fetching diffs, posting comments).
*   `src/slack_client.py`: Sends notifications to Slack.
*   `main.py`: The entry point and orchestrator.

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a Pull Request.

1.  Fork the Project
2.  Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3.  Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the Branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
