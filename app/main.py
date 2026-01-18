import logging
import sys
from .parser import GitArgumentParser

def main():
    logging.info("Logs from your program will appear here!", file=sys.stderr)
    
    git_parser = GitArgumentParser()
    git_parser.parse_and_execute(sys.argv)


if __name__ == "__main__":
    main()
