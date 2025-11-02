"""
Deployment script for Travel Concierge to Vertex AI
Based on Google ADK travel-concierge deployment pattern
"""
import asyncio
import os
import sys

# Add parent directory to path to import travel_concierge
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from absl import app, flags
from dotenv import load_dotenv

from travel_concierge.agent import root_agent

from google.adk.sessions import VertexAiSessionService

import vertexai
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp

FLAGS = flags.FLAGS
flags.DEFINE_string("project_id", None, "GCP project ID")
flags.DEFINE_string("location", "us-central1", "GCP location")
flags.DEFINE_string("bucket", None, "GCP bucket for staging")

flags.DEFINE_string("resource_id", None, "ReasoningEngine resource ID")
flags.DEFINE_bool("create", False, "Creates a new deployment")
flags.DEFINE_bool("quicktest", False, "Try a deployment with one turn")
flags.DEFINE_bool("delete", False, "Deletes an existing deployment")
flags.DEFINE_bool("list", False, "List all deployments")
flags.mark_bool_flags_as_mutual_exclusive(["create", "delete", "quicktest", "list"])


def create_deployment(env_vars: dict[str, str]) -> None:
    """Creates a new ADK deployment to Vertex AI"""
    print("Creating ADK deployment...")
    print(f"Environment variables: {env_vars}")
    
    # Get the backend directory (parent of deployment directory)
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    travel_concierge_path = os.path.join(backend_dir, "travel_concierge")
    
    print(f"Travel concierge path: {travel_concierge_path}")
    
    adk_app = AdkApp(
        agent=root_agent,
        enable_tracing=True,
        env_vars=env_vars,
    )

    remote_agent = agent_engines.create(
        adk_app,
        display_name="Travel-Concierge-ADK-Production",
        description="AI Trip Planner - Multi-Agent Travel Concierge System",
        requirements=[
            "google-adk>=1.16.0",
            "google-cloud-aiplatform[agent_engines]>=1.93.1",
            "google-genai>=1.16.1",
            "pydantic>=2.10.6,<3.0.0",
            "absl-py>=2.2.1,<3.0.0",
            "requests>=2.32.3,<3.0.0",
            "python-dotenv>=1.0.0",
        ],
        extra_packages=[
            travel_concierge_path,  # The main agent package (absolute path)
        ],
    )
    
    print(f"\n✅ Deployment created successfully!")
    print(f"Resource name: {remote_agent.resource_name}")
    print(f"\nSave this resource ID for future operations:")
    print(f"--resource_id={remote_agent.resource_name}")


def delete_deployment(resource_id: str) -> None:
    """Delete an existing deployment"""
    print(f"Deleting deployment: {resource_id}")
    remote_agent = agent_engines.get(resource_id)
    remote_agent.delete(force=True)
    print(f"✅ Deleted deployment: {resource_id}")


def list_deployments() -> None:
    """List all deployments"""
    print("Listing all deployments...")
    deployments = agent_engines.list()
    
    print(f"\n📋 Found {len(list(deployments))} deployments:\n")
    for deployment in agent_engines.list():
        print(f"  • {deployment.display_name}")
        print(f"    Resource: {deployment.resource_name}")
        print(f"    Created: {deployment.create_time}")
        print()


def send_message(
    session_service: VertexAiSessionService,
    resource_id: str,
    message: str
) -> None:
    """Send a test message to the deployed agent"""
    print(f"Testing remote agent: {resource_id}")
    print(f"Message: {message}\n")
    
    # Create session
    session = asyncio.run(
        session_service.create_session(
            app_name=resource_id,
            user_id="test_user"
        )
    )
    
    # Get remote agent
    remote_agent = agent_engines.get(resource_id)
    
    # Stream response
    print("Response:")
    print("-" * 80)
    for event in remote_agent.stream_query(
        user_id="test_user",
        session_id=session.id,
        message=message,
    ):
        print(event)
    print("-" * 80)
    print("\n✅ Test complete")


def main(argv: list[str]) -> None:
    """Main deployment function"""
    load_dotenv()
    
    # Remove GOOGLE_APPLICATION_CREDENTIALS if set incorrectly
    if 'GOOGLE_APPLICATION_CREDENTIALS' in os.environ:
        creds_path = os.environ['GOOGLE_APPLICATION_CREDENTIALS']
        if creds_path == 'path/to/service-account-key.json' or not os.path.exists(creds_path):
            print(f"⚠️  Removing invalid GOOGLE_APPLICATION_CREDENTIALS: {creds_path}")
            del os.environ['GOOGLE_APPLICATION_CREDENTIALS']
            print("✅ Using gcloud auth application-default credentials instead")
    
    # Get configuration from flags or environment
    project_id = FLAGS.project_id or os.getenv("GCP_PROJECT_ID")
    location = FLAGS.location or os.getenv("GCP_LOCATION", "us-central1")
    bucket = FLAGS.bucket or os.getenv("GCP_BUCKET")
    
    print("=" * 80)
    print("🚀 Travel Concierge - ADK Deployment Tool")
    print("=" * 80)
    print(f"Project ID: {project_id}")
    print(f"Location: {location}")
    print(f"Bucket: {bucket}")
    print("=" * 80)
    print()
    
    # Validate required parameters for create/quicktest
    if FLAGS.create or FLAGS.quicktest:
        if not project_id:
            print("❌ Error: Missing GCP_PROJECT_ID")
            print("Set via --project_id flag or GCP_PROJECT_ID environment variable")
            return
        if not location:
            print("❌ Error: Missing GCP_LOCATION")
            return
        if not bucket:
            print("❌ Error: Missing GCP_BUCKET")
            print("Set via --bucket flag or GCP_BUCKET environment variable")
            return
    
    # Initialize Vertex AI
    if project_id and location:
        staging_bucket = f"gs://{bucket}" if bucket else None
        vertexai.init(
            project=project_id,
            location=location,
            staging_bucket=staging_bucket,
        )
        print(f"✅ Vertex AI initialized\n")
    
    # Environment variables to pass to deployed agent
    env_vars = {
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
        "GOOGLE_MAPS_API_KEY": os.getenv("GOOGLE_MAPS_API_KEY", ""),
    }
    
    # Execute requested operation
    if FLAGS.create:
        create_deployment(env_vars)
    
    elif FLAGS.delete:
        if not FLAGS.resource_id:
            print("❌ Error: --resource_id is required for delete")
            return
        delete_deployment(FLAGS.resource_id)
    
    elif FLAGS.list:
        list_deployments()
    
    elif FLAGS.quicktest:
        if not FLAGS.resource_id:
            print("❌ Error: --resource_id is required for quicktest")
            return
        session_service = VertexAiSessionService(project_id, location)
        send_message(
            session_service,
            FLAGS.resource_id,
            "I want to plan a romantic 3-day trip to Goa"
        )
    
    else:
        print("❌ Error: Please specify one of: --create, --delete, --list, or --quicktest")
        print("\nExamples:")
        print("  # Create new deployment")
        print("  python deploy.py --create --project_id=YOUR_PROJECT --bucket=YOUR_BUCKET")
        print()
        print("  # List deployments")
        print("  python deploy.py --list --project_id=YOUR_PROJECT")
        print()
        print("  # Test deployment")
        print("  python deploy.py --quicktest --resource_id=RESOURCE_ID --project_id=YOUR_PROJECT")
        print()
        print("  # Delete deployment")
        print("  python deploy.py --delete --resource_id=RESOURCE_ID --project_id=YOUR_PROJECT")


if __name__ == "__main__":
    app.run(main)
