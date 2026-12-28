from util import dataProcess
import argparse
import os


def collect_json_files(target_path):
    if os.path.isfile(target_path):
        return [target_path]
    json_files = []
    for root, _, files in os.walk(target_path):
        for name in sorted(files):
            if name.endswith(".json") and not name.endswith("-fail_samples.json"):
                json_files.append(os.path.join(root, name))
    return sorted(json_files)


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument("--answer_dir", type=str, required=True,
                        help="answer directory or single json filepath")

    args = parser.parse_args()
    tool = dataProcess.Tool()

    json_files = collect_json_files(args.answer_dir)
    base_dir = args.answer_dir if os.path.isdir(args.answer_dir) else os.path.dirname(args.answer_dir)

    for read_path in json_files:
        rel_path = os.path.relpath(read_path, base_dir) if base_dir else os.path.basename(read_path)
        dataset = tool.read_json(read_path)
        query_keys = tool.iter_query_keys(dataset)
        dataset_length = len(query_keys)

        if dataset_length == 0:
            print(f"[SKIP] {rel_path}: no valid query entries found.\n")
            continue

        evaluate_result = tool.calculate(dataset, "Answer", query_keys)
        print("-" * 20 + f" {rel_path} (N={dataset_length}) " + "-" * 20)
        tool.print_result(evaluate_result, dataset_length)
        print("\n")
