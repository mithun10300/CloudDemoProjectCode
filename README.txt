CLOUD SERVER MONITORING DASHBOARD
=================================

Team: Sushant Neupane, Mithun Kunwar, Nikesh Dahal

1. ABOUT
--------
A web dashboard that monitors a Linux server in real time. It shows CPU usage,
RAM, disk space and the number of running processes, with live line charts
(CPU and RAM history, last 30 readings) and a red warning banner when CPU usage
goes above 80%. The app is packaged as a Docker container and published on
Docker Hub.

Cloud link: virtualization (Ubuntu VM in VirtualBox), monitoring (psutil),
containers (Docker) and an image registry (Docker Hub) - the same building
blocks that public clouds such as AWS and Azure use, at small scale.

2. TECHNOLOGIES
---------------
- Ubuntu in VirtualBox (the monitored server)
- Python 3, psutil (reads CPU, RAM, disk, processes), Flask (web server)
- Chart.js 4.4.1 (live charts, served locally from the static folder)
- Git (version control)
- Docker and Docker Hub (packaging and sharing)

3. PROJECT FILES
----------------
app.py            Flask dashboard (routes: / and /stats)
stats.py          Terminal version that prints live stats
requirements.txt  Python libraries: flask, psutil
Dockerfile        Recipe that builds the Docker image
.dockerignore     Files kept out of the Docker image
.gitignore        Files kept out of Git
static/           Holds chart.umd.min.js (see step 4)

4. GET CHART.JS (REQUIRED FOR THE CHARTS)
-----------------------------------------
chart.umd.min.js is not included in this download. In the project folder run:

    mkdir -p static
    wget -O static/chart.umd.min.js https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js

Without it the cards still work, but the charts stay blank.

5. RUN WITHOUT DOCKER (UBUNTU)
------------------------------
    sudo apt update
    sudo apt install python3-pip python3-venv -y
    cd cloud-monitor
    python3 -m venv venv
    source venv/bin/activate
    pip install psutil flask
    python3 app.py

Open http://localhost:5000 in a browser. Stop with Ctrl+C.

Terminal version only:

    python3 stats.py

6. RUN WITH DOCKER
------------------
Install Docker (Ubuntu):

    sudo apt update
    sudo apt install docker.io -y
    sudo systemctl enable --now docker

If you get "permission denied", put sudo in front of the docker commands.

Build and run:

    docker build -t cloud-monitor:1.0 .
    docker run -d --name monitor -p 5000:5000 --restart unless-stopped cloud-monitor:1.0

Open http://localhost:5000.

Useful commands:

    docker ps
    docker logs monitor
    docker stats --no-stream
    docker restart monitor
    docker stop monitor
    docker start monitor
    docker rm -f monitor

Stop the plain Python app (pkill -f app.py) before starting the container,
because both use port 5000.

7. RUN THE PUBLISHED IMAGE FROM DOCKER HUB
------------------------------------------
    docker run -d --name monitor-hub -p 5050:5000 cynosensei/cloud-monitor:1.0

Open http://localhost:5050. Remove it with: docker rm -f monitor-hub

Publish an image (needs docker login):

    docker tag cloud-monitor:1.0 cynosensei/cloud-monitor:1.0
    docker push cynosensei/cloud-monitor:1.0

8. TEST THE CPU ALERT
---------------------
Run the load on the same machine whose dashboard you are watching:

    for i in $(seq $(nproc)); do yes > /dev/null & done

Stop it with:

    pkill yes

The CPU chart should climb and the red banner appears above 80% CPU.

9. HOW IT WORKS
---------------
1. psutil reads CPU, RAM, disk and process data from the operating system.
2. Flask returns the numbers as JSON at the /stats route.
3. The web page asks /stats every 2 seconds and updates the cards and charts.

Architecture: Browser -> Docker container (Flask + psutil) -> Ubuntu VM ->
VirtualBox on the host computer.

10. NOTES AND LIMITS
--------------------
- Inside a container, psutil reports the CPU, RAM and disk of the machine the
  container runs on (the Ubuntu VM). The process count shows only the
  container's own processes unless it is started with --pid=host.
- No stored history: refreshing the page empties the charts.
- Plain HTTP and no login. A real deployment would add HTTPS (for example with
  Nginx) and authentication.
- Docker Compose is not used. The project has a single container.
- Flask's built-in development server is used, which is fine for a demo.

11. FUTURE WORK
---------------
- Run the same image on an Azure or AWS VM
- Add HTTPS with Nginx and authentication
- Monitor several servers on one page
- Store history in a database
- Add a GitHub Actions pipeline that rebuilds the image on every push
