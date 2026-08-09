import time
import requests
import schedule
import docker

PROMETHEUS_URL = "http://prometheus:9090"
API_URL = "http://employee-api:8000/health"
CONTAINER_NAME = "aiops-employee-api"

docker_client = docker.from_env()


def check_api_health():
    """Check Employee API and trigger self-healing if necessary."""

    try:
        response = requests.get(API_URL, timeout=5)

        if response.status_code == 200:
            print("✅ Employee API is healthy", flush=True)
            return True

        print(
            f"⚠️ Employee API returned HTTP {response.status_code}",
            flush=True
        )
        return False

    except requests.exceptions.RequestException as error:
        print(
            f"🚨 Employee API is unavailable: {error}",
            flush=True
        )

        self_heal_api()
        return False


def self_heal_api():
    """Restart the Employee API container."""

    print(
        f"🔧 Self-healing: restarting {CONTAINER_NAME}...",
        flush=True
    )

    try:
        container = docker_client.containers.get(CONTAINER_NAME)

        print(
            f"📦 Current container status: {container.status}",
            flush=True
        )

        container.restart(timeout=10)

        print(
            "🔄 Employee API container restarted",
            flush=True
        )

        time.sleep(5)

        verify_api_recovery()

    except docker.errors.NotFound:
        print(
            f"❌ Container {CONTAINER_NAME} was not found",
            flush=True
        )

    except docker.errors.APIError as error:
        print(
            f"❌ Docker API error: {error}",
            flush=True
        )


def verify_api_recovery():
    """Verify that the Employee API recovered."""

    for attempt in range(1, 6):

        try:
            response = requests.get(
                API_URL,
                timeout=5
            )

            if response.status_code == 200:
                print(
                    f"✅ Self-healing successful! "
                    f"Employee API recovered on attempt {attempt}",
                    flush=True
                )
                return

        except requests.exceptions.RequestException:
            pass

        print(
            f"⏳ Waiting for API recovery "
            f"(attempt {attempt}/5)...",
            flush=True
        )

        time.sleep(3)

    print(
        "❌ Employee API did not recover after self-healing",
        flush=True
    )


def check_prometheus():
    """Check whether Prometheus is healthy."""

    try:
        response = requests.get(
            f"{PROMETHEUS_URL}/-/healthy",
            timeout=5
        )

        if response.status_code == 200:
            print("✅ Prometheus is healthy", flush=True)
        else:
            print(
                f"⚠️ Prometheus returned HTTP {response.status_code}",
                flush=True
            )

    except requests.exceptions.RequestException as error:
        print(
            f"🚨 Prometheus is unavailable: {error}",
            flush=True
        )


def check_api_requests():
    """Query Prometheus for API request metrics."""

    try:
        response = requests.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": "api_requests_total"},
            timeout=5
        )

        response.raise_for_status()

        data = response.json()
        results = data.get("data", {}).get("result", [])

        if results:
            for result in results:
                value = result["value"][1]

                print(
                    f"📊 API requests: {value}",
                    flush=True
                )
        else:
            print(
                "⚠️ No API request metrics found",
                flush=True
            )

    except requests.exceptions.RequestException as error:
        print(
            f"🚨 Prometheus query failed: {error}",
            flush=True
        )


def monitoring_cycle():

    print("\n" + "=" * 50, flush=True)
    print(
        "🤖 Autonomous Cloud Operations Monitor",
        flush=True
    )
    print("=" * 50, flush=True)

    check_api_health()
    check_prometheus()
    check_api_requests()

    print("=" * 50, flush=True)


print(
    "🤖 AI Operations Engine started",
    flush=True
)

print(
    "Monitoring Employee API and Prometheus...",
    flush=True
)

print(
    "⏳ Waiting 10 seconds for services to initialize...",
    flush=True
)

time.sleep(10)

monitoring_cycle()

schedule.every(30).seconds.do(monitoring_cycle)

while True:
    schedule.run_pending()
    time.sleep(1)
