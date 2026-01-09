import logging
from app import create_app, db
from app.worker.scheduler import init_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask application
app = create_app()

# Initialize scheduler within app context
with app.app_context():
    # Create tables if they don't exist
    db.create_all()

    # Initialize the background scheduler
    init_scheduler(app)
    logger.info("Application started with scheduler initialized")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
