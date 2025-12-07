# Placeholder for README.md
# AI Enhanced DevSecOps Pipeline

This project implements an AI-enhanced DevSecOps pipeline that leverages AI models to analyze security scan results, generate test cases, and provide code fixes. The pipeline integrates with various security scanning tools and uses AI to interpret results and suggest improvements.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [Jenkins Pipeline Integration](#jenkins-pipeline-integration)
  - [Command Line Usage](#command-line-usage)
- [Directory Structure](#directory-structure)
- [Supported Tools](#supported-tools)
- [Step-by-Step Setup Guide](#step-by-step-setup-guide)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

- 🧠 **AI-Enhanced Analysis**: Utilizes AI models (Claude, Gemini) to analyze security scan results
- 🛠️ **Auto-Generated Fixes**: Suggests code fixes for security vulnerabilities and code quality issues
- 🔄 **Seamless Integration**: Works with existing CI/CD pipelines (Jenkins, GitHub Actions)
- 📊 **Comprehensive Reports**: Generates detailed reports with findings and recommendations
- 🧪 **Test Case Generation**: Creates test cases to verify fixes and improve code coverage
- 🔌 **Multi-Tool Support**: Integrates with JaCoCo, SonarQube, OWASP Dependency Check, Trivy, and ZAP

## Architecture

The AI Enhanced DevSecOps Pipeline connects your existing security scanning tools with AI models to provide intelligent analysis and recommendations:

```
Security Scans → AI Analysis → Generated Fixes → Jenkins Pipeline Integration
```

1. Security tools (JaCoCo, SonarQube, etc.) produce reports
2. AI-enhanced pipeline parses and analyzes these reports
3. AI models suggest fixes and improvements
4. Results are integrated back into the CI/CD pipeline

## Requirements

- Python 3.8+
- Jenkins LTS (2.375.4+)
- Required Jenkins plugins:
  - Pipeline Utility Steps
  - Credentials Binding
  - Workflow Aggregator
  - Git
  - Email Extension
  - JaCoCo
  - SonarQube Scanner
  - OWASP Dependency-Check
  - Warnings Next Generation
  - OWASP ZAP
- API access to at least one of:
  - Anthropic Claude API
  - Google Gemini API

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/ai-devsecops.git
cd ai-devsecops
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
pip install -e .
```

### 3. Run the setup script

```bash
# Install dependencies and set up initial configuration
bash jenkins/scripts/setup_ai_integration.sh --install-deps --config-only

# OR to also configure Jenkins (requires Jenkins to be running)
bash jenkins/scripts/setup_ai_integration.sh --install-deps --setup-jenkins
```

### 4. Configure AI API credentials

Edit the `resources/config/ai-config.json` file and add your API keys:

```json
{
    "api_keys": {
        "anthropic": "YOUR_ANTHROPIC_API_KEY",
        "gemini": "YOUR_GEMINI_API_KEY"
    }
}
```

## Configuration

The main configuration file is located at `resources/config/ai-config.json`. It includes settings for:

- API keys for AI models
- Model configuration (temperature, max tokens, etc.)
- Report settings (output formats, email notifications)
- Threshold values for different types of issues

Example configuration:

```json
{
    "api_keys": {
        "anthropic": "YOUR_ANTHROPIC_API_KEY",
        "gemini": "YOUR_GEMINI_API_KEY"
    },
    "default_model": "anthropic",
    "models": {
        "anthropic": {
            "model_name": "claude-3-sonnet-20240229",
            "max_tokens": 4096,
            "temperature": 0.3
        },
        "gemini": {
            "model_name": "gemini-pro",
            "max_tokens": 2048,
            "temperature": 0.2
        }
    },
    "report_settings": {
        "export_path": "./ai_reports",
        "notification_email": "devops-team@example.com",
        "send_email_notifications": false,
        "export_formats": ["html", "markdown", "json"]
    },
    "thresholds": {
        "code_coverage": 80,
        "critical_vulnerabilities": 0,
        "high_vulnerabilities": 2
    }
}
```

## Usage

### Jenkins Pipeline Integration

#### 1. Configure Jenkins Shared Library

1. In Jenkins, go to **Manage Jenkins > System**
2. Under **Global Pipeline Libraries**, add a new library:
   - Name: `ai-devsecops-lib`
   - Default version: `main`
   - Source Code Management: Modern SCM > Git
   - Project Repository: URL to your repository
   - Path to shared libraries: `jenkins/shared_libraries`

#### 2. Create a Jenkins Pipeline

Create a Jenkinsfile that uses the AI DevSecOps shared library:

```groovy
@Library('ai-devsecops-lib') _

pipeline {
    agent any
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Build') {
            steps {
                sh 'mvn clean package'
            }
        }
        
        stage('Test') {
            steps {
                sh 'mvn test'
            }
            post {
                always {
                    jacoco()
                }
            }
        }
        
        stage('Security Scan') {
            parallel {
                stage('SonarQube Analysis') {
                    steps {
                        withSonarQubeEnv('SonarQube') {
                            sh 'mvn sonar:sonar'
                        }
                    }
                }
                
                stage('Dependency Check') {
                    steps {
                        sh 'mvn org.owasp:dependency-check-maven:check'
                    }
                }
                
                stage('Trivy Scan') {
                    steps {
                        sh 'trivy fs --format json --output trivy-results.json .'
                    }
                }
            }
        }
        
        stage('AI Analysis') {
            steps {
                aiDevSecOps(
                    reportsDir: "${WORKSPACE}/target",
                    scanTypes: ["jacoco", "sonarqube", "dependency-check", "trivy"],
                    generateFixes: true,
                    sendEmail: true
                )
            }
        }
    }
}
```

### Command Line Usage

You can also run the AI analysis directly from the command line:

```bash
# Basic usage - detect reports in current directory
python jenkins/scripts/run_analysis.py

# Specify report directory and output directory
python jenkins/scripts/run_analysis.py --reports-dir ./my-reports --output-dir ./ai-output

# Analyze only specific types of reports
python jenkins/scripts/run_analysis.py --scan-type dependency-check

# Generate fixes for detected issues
python jenkins/scripts/run_analysis.py --generate-fixes

# Send email notification with results
python jenkins/scripts/run_analysis.py --email

# Enable debug logging
python jenkins/scripts/run_analysis.py --debug
```

## Directory Structure

```
ai-devsecops/
├── src/
│   ├── client/             # AI client implementations
│   ├── parser/             # Security report parsers
│   ├── generator/          # Fix/test generators
│   ├── util/               # Utility functions
│   ├── config/             # Configuration handling
│   └── pipeline/           # Pipeline integration code
├── resources/
│   ├── templates/          # Prompt and report templates
│   └── config/             # Configuration files
├── tests/                  # Unit tests
├── jenkins/
│   ├── shared_libraries/   # Jenkins shared library
│   └── scripts/            # Setup and analysis scripts
├── requirements.txt        # Python dependencies
├── setup.py                # Package installation
└── README.md               # This file
```

## Supported Tools

| Tool | Parser | Supported Output Formats |
|------|--------|--------------------------|
| JaCoCo | `jacoco_parser.py` | XML |
| SonarQube | `sonarqube_parser.py` | JSON, XML |
| OWASP Dependency Check | `dependency_check_parser.py` | XML, JSON |
| Trivy | `trivy_parser.py` | JSON, Text |
| OWASP ZAP | `zap_parser.py` | XML, JSON, HTML |

## Step-by-Step Setup Guide

This guide walks you through setting up the AI Enhanced DevSecOps pipeline on a Jenkins server running on Ubuntu.

### Prerequisites

1. Ubuntu Server (18.04 LTS or newer)
2. Jenkins installed and running
3. Git installed
4. Python 3.8+ installed
5. Maven or other build tool for your project

### Step 1: Install Jenkins and Required Tools

```bash
# Update package index
sudo apt update

# Install OpenJDK
sudo apt install openjdk-11-jdk -y

# Install Jenkins
wget -q -O - https://pkg.jenkins.io/debian-stable/jenkins.io.key | sudo apt-key add -
sudo sh -c 'echo deb https://pkg.jenkins.io/debian-stable binary/ > /etc/apt/sources.list.d/jenkins.list'
sudo apt update
sudo apt install jenkins -y

# Start Jenkins
sudo systemctl start jenkins

# Install Git
sudo apt install git -y

# Install Python and Pip
sudo apt install python3 python3-pip -y

# Install Maven (if using Java projects)
sudo apt install maven -y

# Install security scanning tools
sudo apt install trivy -y

# Install pip packages globally
sudo pip3 install requests jinja2 pyyaml
```

### Step 2: Install Required Jenkins Plugins

1. Access Jenkins web interface at `http://your-server-ip:8080`
2. Navigate to **Manage Jenkins** > **Manage Plugins** > **Available**
3. Search for and install the following plugins:
   - Pipeline Utility Steps
   - Credentials Binding
   - Pipeline
   - Git
   - Email Extension
   - JaCoCo
   - SonarQube Scanner
   - OWASP Dependency-Check
   - Warnings Next Generation
   - OWASP ZAP

4. Click **Install without restart**
5. Select **Restart Jenkins when installation is complete and no jobs are running**

### Step 3: Set Up the AI DevSecOps Pipeline

```bash
# Create a directory for the project
mkdir -p /opt/ai-devsecops
cd /opt/ai-devsecops

# Clone the repository
git clone https://github.com/yourusername/ai-devsecops.git .

# Set permissions
sudo chown -R jenkins:jenkins /opt/ai-devsecops

# Install Python dependencies
sudo pip3 install -r requirements.txt
sudo pip3 install -e .

# Run the setup script
sudo -u jenkins bash jenkins/scripts/setup_ai_integration.sh --install-deps --config-only
```

### Step 4: Configure AI API Keys

1. Edit the configuration file:

```bash
sudo -u jenkins nano resources/config/ai-config.json
```

2. Update the API keys:

```json
{
    "api_keys": {
        "anthropic": "YOUR_ANTHROPIC_API_KEY",
        "gemini": "YOUR_GEMINI_API_KEY"
    },
    "default_model": "anthropic"
}
```

3. Save and exit the editor

### Step 5: Configure Jenkins Shared Library

1. Log in to Jenkins web interface
2. Navigate to **Manage Jenkins** > **System**
3. Scroll down to **Global Pipeline Libraries**
4. Click **Add** and configure:
   - Name: `ai-devsecops-lib`
   - Default version: `main`
   - Retrieval method: **Modern SCM**
   - Select **Git**
   - Project Repository: `https://github.com/yourusername/ai-devsecops.git`
   - Credentials: (Add if repository is private)
   - Path to shared libraries: `jenkins/shared_libraries`
5. Click **Save**

### Step 6: Create Jenkins Credentials for API Keys (Optional)

1. Navigate to **Manage Jenkins** > **Credentials** > **System** > **Global credentials**
2. Click **Add Credentials**
3. Select **Secret text** as Kind
4. Enter your Anthropic API key as Secret
5. Set ID as `anthropic-api-key`
6. Add a description and click **OK**
7. Repeat for Gemini API key with ID `gemini-api-key`

### Step 7: Create a Jenkins Pipeline Job

1. From Jenkins dashboard, click **New Item**
2. Enter a name for your pipeline (e.g., `ai-enhanced-devsecops`)
3. Select **Pipeline** and click **OK**
4. In the configuration page:
   - Under **Pipeline**:
     - Definition: **Pipeline script from SCM**
     - SCM: **Git**
     - Repository URL: URL of your project repository
     - Branch Specifier: `*/main` (or your target branch)
     - Script Path: `Jenkinsfile` (ensure this file exists in your project)
5. Click **Save**

### Step 8: Create a Jenkinsfile in Your Project

Create a `Jenkinsfile` in the root of your project repository:

```groovy
@Library('ai-devsecops-lib') _

pipeline {
    agent any
    
    environment {
        // Optional: Use Jenkins credentials if configured in Step 6
        // ANTHROPIC_API_KEY = credentials('anthropic-api-key')
        // GEMINI_API_KEY = credentials('gemini-api-key')
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Build') {
            steps {
                sh 'mvn clean package'
            }
        }
        
        stage('Test') {
            steps {
                sh 'mvn test'
            }
            post {
                always {
                    jacoco()
                }
            }
        }
        
        stage('Security Scan') {
            parallel {
                stage('SonarQube Analysis') {
                    steps {
                        withSonarQubeEnv('SonarQube') {
                            sh 'mvn sonar:sonar'
                        }
                    }
                }
                
                stage('Dependency Check') {
                    steps {
                        sh 'mvn org.owasp:dependency-check-maven:check'
                    }
                }
                
                stage('Trivy Scan') {
                    steps {
                        sh 'trivy fs --format json --output trivy-results.json .'
                    }
                }
            }
        }
        
        stage('AI Analysis') {
            steps {
                aiDevSecOps(
                    reportsDir: "${WORKSPACE}/target",
                    scanTypes: ["jacoco", "sonarqube", "dependency-check", "trivy"],
                    generateFixes: true,
                    sendEmail: true
                )
            }
        }
    }
    
    post {
        always {
            archiveArtifacts artifacts: 'ai_reports/**', allowEmptyArchive: true
        }
    }
}
```

### Step 9: Run the Pipeline

1. Go to your Jenkins dashboard
2. Open the pipeline job you created
3. Click **Build Now** to start the pipeline
4. Monitor the console output for any issues
5. After completion, check the archived artifacts for AI-generated reports

### Step 10: Configure Email Notifications (Optional)

1. Navigate to **Manage Jenkins** > **System**
2. Scroll down to **E-mail Notification** section
3. Configure SMTP server details
4. Test email configuration
5. Update the `ai-config.json` file to enable email notifications:

```bash
sudo -u jenkins nano /opt/ai-devsecops/resources/config/ai-config.json
```

Update the report settings:

```json
"report_settings": {
    "export_path": "./ai_reports",
    "notification_email": "your-team@example.com",
    "send_email_notifications": true,
    "export_formats": ["html", "markdown", "json"]
}
```

## Troubleshooting

### Jenkins Cannot Find Python Modules

If Jenkins is unable to find the Python modules, ensure that they are installed in a location accessible to the Jenkins user:

```bash
sudo -u jenkins pip3 install -r /opt/ai-devsecops/requirements.txt
sudo -u jenkins pip3 install -e /opt/ai-devsecops
```

### API Connection Issues

If you encounter API connection issues:

1. Verify your API keys are correct
2. Check network connectivity from the Jenkins server to the API endpoints
3. Look for error messages in the Jenkins console output

### Report Parsing Errors

If the parsers are unable to read the security scan reports:

1. Check that the report files exist in the expected location
2. Verify the format of the reports matches what the parsers expect
3. Run the analysis script with the `--debug` flag for more detailed error messages:

```bash
python jenkins/scripts/run_analysis.py --debug
```

### Permission Issues

If you encounter permission issues:

```bash
# Fix ownership of the project directory
sudo chown -R jenkins:jenkins /opt/ai-devsecops

# Fix permissions on the script files
sudo chmod +x /opt/ai-devsecops/jenkins/scripts/*.sh
sudo chmod +x /opt/ai-devsecops/jenkins/scripts/*.py
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
