# TASKBOARD - CI/CD - AWS


### OVERVIEW
An Automated CI/CD pipeline that tests, scans, builds, pushes and deploys a Dockerized
application onto an AWS EC2 Instance.
The Pipeline Integrates Pytest, Pylint, Trivy and Amazon ECR and Amazon Systems Manager
(SSM), with secure AWS Authentication using OIDC.
The application is served over HTTPS protocol using Caddy as a Reverse-Proxy and DuckDNS
for domain resolution.


### TECHNOLOGIES USED
1. The APPLICATION uses Python, Flask API and SQLite for database.
2. DOCKER is used for Containerization.
3. GITHUB ACTIONS and YAML are used for the CI/CD workflow.
4. Amazon Web Services
   - Virtual Private Cloud (VPC)
   - Elastic Compute Cloud (EC2)
   - Elastic Container Registry (ECR)
   - Identity and Access Management
   - Amazon Systems Manager

5. OpenID Connect (OIDC) for AWS Authentication.
6. Trivy for Docker image scanning.
7. Pytest and PyLint for code testing.
8. Github for Version Control.

### ARCHITECTURE
```text
GitHub Repository
↓
GitHub Actions (Runner)
↓
Code Linting (Pylint) + Code Testing (Pytest)
↓
Upload Test Report (Artifacts)
↓
AWS Authentication (OIDC + IAM)
↓
Amazon ECR Login
↓
Docker Image Building
↓
Image Scanning (Trivy)
↓
Upload Trivy Image Scan Report (Artifacts)
↓
Push Image to ECR
↓
AWS Authentication (OIDC + IAM)
↓
Systems Manager (SSM)
↓
EC2 Instance
↓
Pull Image from ECR (EC2 IAM Role)
↓
Stop and Remove Old running container
↓
Run Updated Docker Container
```

### APPLICATION REQUEST FLOW

```text
Browser
↓
DuckDNS (Domain Resolution)
↓
EC2 Elastic IP
↓
EC2 Instance
↓
Caddy Reverse-Proxy (HTTPS port 443)
↓
Host Port 8000
↓
Container Port 5000
↓
TaskBoard Application
```

Note: DuckDNS resolves the domain name to the Elastic IP. The Browser then establishes a secure HTTPS connection with Caddy on port 443.
Caddy forwards the requests to the TaskBoard Application Container.


## WORKFLOW

The Workflow is Triggered on Push to the MAIN Branch in the Repository.
### JOB-1 (Setup-Installation-Testing)
This job Runs on the Ubuntu Latest version in the Actions Runner.

In the first step we used an action "actions-checkout@v4" to access the GitHub Repository and the pushed application files
to perform tasks.
Then we Setup Python Test and Execute the Application files and the Application uses Python Programming Language.
The Third step is to Install the Application Dependencies from the "requirements.txt" file and install them using the Python pip module.

After the Dependencies are successfully installed, as the workflow uploads both code testing and code linting reports at once we create a folder to store both of them and upload the folder itself using Artifacts "actions/upload-artifact@v4".

Then the Testing and Linting of the code is done only when the "Imstall-Dependencies" step is succeeded
-> (if: ${{ steps.dependencies.outcome == 'success' }})

The Code Linting report format is set to "text" and text fails only when the condition is true "--fail-under=8.0".
-> "working-directory: ./TASK-BOARD" ensures to fetch the application file from the correct location.

The Code Testing report format is generated in the 'JUnit xml' format so that the report is generated in an easily understandable and detailed manner which contains the following test information
-> Number of tests executed
-> Passed Tests
-> Failed Tests
-> Errors
-> Execution Format

Here are the Testing and Linting Reports of the TASK-BOARD Application.
### Pylint Report
``` text
************* Module app
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:10:4: W0621: Redefining name 'app' from outer scope (line 125) (redefined-outer-name)

-----------------------------------
Your code has been rated at 9.68/10
```

### Pytest Report
``` text
<testsuites name="pytest tests">
<testsuite name="pytest" errors="0" failures="0" skipped="0" tests="7" time="0.287" timestamp="2027-01-02T17:05:02.938332+00:00" hostname="ip-10-0-135-116">
<testcase classname="tests.test_app" name="test_home_page_loads" time="0.081"/>
<testcase classname="tests.test_app" name="test_health_endpoint" time="0.004"/>
<testcase classname="tests.test_app" name="test_create_and_list_task" time="0.005"/>
<testcase classname="tests.test_app" name="test_create_task_requires_title" time="0.003"/>
<testcase classname="tests.test_app" name="test_update_task_completion" time="0.005"/>
<testcase classname="tests.test_app" name="test_delete_task" time="0.005"/>
<testcase classname="tests.test_app" name="test_update_missing_task_returns_404" time="0.004"/>
</testsuite>
</testsuites>
```

Then these Reports are Uploaded as Artifacts.

### JOB-2 (Build-Scan)
