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
    parser.add_argument("--output_dir", type=str, default=None,
                        help="optional directory to save failure samples")

    args = parser.parse_args()
    tool = dataProcess.Tool()
    if args.output_dir is not None:
        tool.make_multilevel_directory(args.output_dir)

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

        pre_file_str = os.path.splitext(os.path.basename(read_path))[0]
        fail_samples_path = (
            os.path.join(args.output_dir, f"{pre_file_str}-fail_samples.json")
            if args.output_dir is not None
            else None
        )

        sample_entry = dataset[query_keys[0]]
        has_list1 = any(k in sample_entry for k in ("RecommendationList1", "NaiveApi"))

        print("=" * 20 + f" {rel_path} (N={dataset_length}) " + "=" * 20)
        if has_list1:
            gpt_result = tool.calculate(dataset, "RecommendationList1", query_keys, fail_samples_path)
            macar_result = tool.calculate(dataset, "FinalAnswer", query_keys)
            print("-" * 16 + " Agent1 / NaiveApi " + "-" * 16)
            tool.print_result(gpt_result, dataset_length)
            print("-" * 16 + " MACAR / FinalAnswer " + "-" * 16)
            tool.print_result(macar_result, dataset_length)
        else:
            single_result = tool.calculate(dataset, "FinalAnswer", query_keys, fail_samples_path)
            tool.print_result(single_result, dataset_length)
        print()
