# Assignment Submission Portal with Jenkins CI

A Flask assignment submission portal, tested and reported by a Jenkins pipeline
that runs on a Docker agent.

## Files
| File | Purpose |
|---|---|
| `app.py` | The portal: form, validation, saved submissions |
| `test_app.py` | Automated tests |
| `generate_report.py` | Builds `report.json` from the test results |
| `send_report.py` | Sends `report.json` to the receiver |
| `receiver.py` | Local receiver; saves `testreport.json` |
| `Jenkinsfile` | The pipeline |
| `jenkins/` | Docker setup for the Controller and Agent |

## Run the application (Python 3.10+)
    pip install -r requirements.txt
    python app.py          # http://127.0.0.1:5000
    python -m pytest -v    # run the tests

## Run the receiver (on the host, outside Docker)
    python receiver.py     # port 5001, bound to 0.0.0.0

## Set up Jenkins
Replace `CHANGE-ME` in `jenkins/.env` and `Jenkinsfile` with your registration number.

1. In `jenkins/`, copy `.env.example` to `.env` and set `REG`.
2. `docker compose up -d controller`, then open http://localhost:8080.
3. Unlock: `docker exec <REG>-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword`
4. Install the suggested plugins and create an admin user.
5. Manage Jenkins > Nodes > Built-In Node > Configure: executors = 0.
6. New Node `<REG>-linux`, Permanent Agent: 1 executor, remote root `/home/jenkins/agent`,
   label `<REG>-linux`, launch method "connect to the controller".
7. Put the node's secret in `.env` as `AGENT_SECRET`, then `docker compose up -d --build agent`.
8. New Item `<REG>-assignment-pipeline` (Pipeline) > Pipeline script from SCM > Git >
   repository URL, branch `*/main`, script path `Jenkinsfile`.
9. Click Build Now once. SCM polling then starts builds after each push.

## Monitor resources
    docker stats

CI runs on Jenkins.
