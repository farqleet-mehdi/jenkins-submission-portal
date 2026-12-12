pipeline {
    // Replace Fa23-BAI-059 with your registration number (lowercase)
    agent { label 'Fa23-BAI-059-linux' }

    options { skipDefaultCheckout() }

    // Check GitHub for new commits about every 2 minutes
    triggers { pollSCM('H/2 * * * *') }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                // Remove old results so a report can never show a previous build's tests
                sh 'rm -f results.xml report.json'
                script {
                    def scmVars = checkout scm
                    env.GIT_COMMIT = scmVars.GIT_COMMIT
                    env.GIT_BRANCH = scmVars.GIT_BRANCH
                    env.GIT_URL = scmVars.GIT_URL
                }
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name:     ${env.JOB_NAME}"
                echo "Build number: ${env.BUILD_NUMBER}"
                echo "Agent name:   ${env.NODE_NAME}"
                sh 'hostname && python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                // catchError: mark the build FAILED but still run the report stages
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        python3 -m venv .venv
                        .venv/bin/pip install -r requirements.txt
                    '''
                }
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '.venv/bin/python -m pytest -v --junitxml=results.xml'
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh 'python3 generate_report.py'
            }
        }

        stage('Archive Artifacts') {
            steps {
                junit testResults: 'results.xml', allowEmptyResults: true
                archiveArtifacts artifacts: 'results.xml, report.json', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'python3 send_report.py'
            }
        }
    }
}


