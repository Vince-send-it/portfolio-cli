import warnings

warnings.filterwarnings("ignore")

from dotenv import load_dotenv
from cli.commands import run

load_dotenv()

if __name__ == "__main__":
    run()
