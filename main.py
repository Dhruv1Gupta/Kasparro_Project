import argparse
from src.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(description='Kasparro resume screening pipeline')
    parser.add_argument('--resumes', default='resumes')
    parser.add_argument('--output', default='output/results.json')
    args = parser.parse_args()
    results = run(args.resumes, args.output)
    print(f'Processed {len(results)} resume(s). Results written to {args.output}')


if __name__ == '__main__':
    main()
