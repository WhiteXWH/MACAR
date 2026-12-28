import json
import os
import re
import yaml
import openai
import numpy as np


class Tool:
    rank = [3, 5, 10]
    GT_KEYS = ("GroundTruth", "Ground Truth", "APIs", "APIS")
    ANSWER_KEY_FALLBACKS = {
        "FinalAnswer": ("FinalAnswer", "Answer", "answer", "GPT_answer", "BIKER_answer"),
        "Answer": ("Answer", "FinalAnswer", "answer", "GPT_answer", "BIKER_answer"),
        "RecommendationList1": ("RecommendationList1", "NaiveApi"),
        "NaiveApi": ("NaiveApi", "RecommendationList1"),
    }

    @staticmethod
    def get_answer_from_gpt(model, query, tem):
        key_path = 'data/Key.yaml'

        with open(key_path, 'r') as file:
            key = yaml.safe_load(file)
            file.close()

        openai.api_key = key

        messages = [
            {"role": "system", "content": "You are an experienced Java developer."},
            {"role": "user", "content": query}
        ]

        response = openai.ChatCompletion.create(
            model=model,
            messages=messages,
            temperature=tem,
            timeout=300,
        )

        return response['choices'][0]['message']['content']

    @staticmethod
    def read_json(path, coding='utf-8'):
        with open(path, 'r', encoding=coding) as file:
            data = json.load(file)
            file.close()
        return data

    def write_json(self, json_path, data, dump=4):
        # json_str = json.dumps(data, indent=dump)
        if not os.path.exists(json_path):
            with open(json_path, 'w') as f:
                json.dump({}, f)

        total_data = self.read_json(json_path)

        for item in data:
            total_data[item] = data[item]

        with open(json_path, 'w') as f:
            json.dump(total_data, f, indent=dump)

    @staticmethod
    def make_multilevel_directory(path):
        if not os.path.exists(path):
            try:
                os.makedirs(path, exist_ok=True)
                print(f"Multilevel directory '{path}' created successfully.")
            except OSError as error:
                print(f"Error: {error}. Could not create directory '{path}'.")

    def judge_path_is_exist(self, path):
        result_length = 0
        if os.path.exists(path):
            result_length = len(self.read_json(path))
        else:
            last_level = path.rsplit("/", 1)[0]
            self.make_multilevel_directory(last_level)
        return result_length

    @staticmethod
    def remove_parentheses_with_args(text):
        result = ""
        stack = []
        for item in text:
            if item == "(":
                stack.append("(")
            elif item == ")":
                if stack:
                    stack.pop()
            if not stack and item != ")":
                result += item

        return result

    @staticmethod
    def remove_unnecessary_str(text):
        text = text.replace(",", "")
        text = text.replace("#", ".")
        text = text.replace("`", "")
        text = text.replace("[]", "")
        text = text.replace("*", "")

        dash_match = re.match(
            r'^(\s*\d+\.\s*)?([A-Za-z0-9_.$<>]+)\s*-\s*([A-Za-z0-9_<>]+)\s*\([^()]*\)',
            text,
        )
        if dash_match:
            prefix = dash_match.group(1) or ""
            left_path = dash_match.group(2)
            rhs_method = dash_match.group(3)
            last_seg = left_path.rsplit(".", 1)[-1]
            if last_seg == rhs_method and rhs_method[0].islower():
                text = prefix + left_path
            else:
                text = prefix + left_path + "." + rhs_method
        elif "->" not in text:
            text = re.sub(r'-.*', '', text)
        text = re.sub(r'^\s*\d+\.\s*', '', text)
        text = re.sub(r'\s+', '', text)
        text = re.sub(r':.*$', '', text)
        # text = re.sub(r'\.\s*<.*?>', '', text)

        return text

    @staticmethod
    def check_constructor(method):
        dot_split = [part for part in method.split(".") if part]

        if len(dot_split) < 2:
            return False

        if dot_split[-1] in ("<init>", "__init__"):
            return True

        if dot_split[-1] == dot_split[-2] and dot_split[-1][0].isupper():
            return True

        return False

    @classmethod
    def normalize_constructor(cls, method):
        if cls.check_constructor(method):
            dot_split = [part for part in method.split(".") if part]
            return ".".join(dot_split[:-1] + ["<init>"])
        return method

    def evaluate_(self, ground_truth, answer):

        if isinstance(answer, str):
            answer = answer.splitlines()

        gt_set = set()
        for api in ground_truth:
            api = self.remove_unnecessary_str(api)
            api = self.remove_parentheses_with_args(api)
            api = self.normalize_constructor(api)
            if api:
                gt_set.add(api)

        tmp_map = np.zeros(3)
        tmp_mrr = np.zeros(3)
        success_rate = np.zeros(3)
        pos = np.zeros(3)

        if not gt_set:
            return [success_rate, tmp_mrr, tmp_map]

        seen_preds = set()
        matched_gt = set()
        hits = [0, 0, 0]
        prev_rank = 0

        for raw_api in answer:
            if not raw_api:
                continue
            stripped = raw_api.lstrip(" \t*`")
            match = re.match(r'^(\d+)\.', stripped)
            if not match:
                continue

            printed_rank = int(match.group(1))
            if printed_rank < 1 or printed_rank > 10:
                continue

            pred_api = self.remove_unnecessary_str(raw_api)
            pred_api = self.remove_parentheses_with_args(pred_api)
            pred_api = self.normalize_constructor(pred_api)
            if not pred_api:
                continue

            rank = max(prev_rank + 1, printed_rank)
            if rank > 10:
                break
            prev_rank = rank

            if pred_api in seen_preds:
                continue
            seen_preds.add(pred_api)

            if pred_api in gt_set and pred_api not in matched_gt:
                matched_gt.add(pred_api)
                for j, k in enumerate(self.rank):
                    if rank <= k:
                        if pos[j] == 0:
                            pos[j] = rank
                            success_rate[j] = 1
                        else:
                            pos[j] = min(pos[j], rank)
                        hits[j] += 1
                        tmp_map[j] += hits[j] / rank

        tmp_map /= len(gt_set)

        for j in range(3):
            if pos[j]:
                tmp_mrr[j] = 1 / pos[j]

        return [success_rate, tmp_mrr, tmp_map]

    def print_result(self, evaluate_result, length):
        evaluate_result /= length
        evaluate_result = np.round(evaluate_result, 3)
        for i in range(3):
            print(f"TOP{self.rank[i]} Success Rate: {evaluate_result[0][i]}," + " " +
                  f" MRR: {evaluate_result[1][i]}, MAP: {evaluate_result[2][i]}")

    @classmethod
    def iter_query_keys(cls, data):
        return [
            k for k, v in data.items()
            if isinstance(v, dict) and any(gk in v for gk in cls.GT_KEYS)
        ]

    @classmethod
    def get_ground_truth(cls, entry):
        for key in cls.GT_KEYS:
            if key in entry:
                return entry[key]
        raise KeyError(f"No ground-truth key found in entry (tried {cls.GT_KEYS})")

    @classmethod
    def resolve_answer_key(cls, entry, answer_name):
        if answer_name in entry:
            return answer_name
        for key in cls.ANSWER_KEY_FALLBACKS.get(answer_name, ()):
            if key in entry:
                return key
        raise KeyError(f"No answer key found for '{answer_name}' in entry keys {list(entry.keys())}")

    @staticmethod
    def normalize_answer(answer, answer_key=None):
        if isinstance(answer, str):
            answer = answer.splitlines()
        if answer_key == "BIKER_answer":
            return [
                re.sub(r'^Rank(\d+):(.*)$', r'\1. \2', line.strip())
                for line in answer
                if isinstance(line, str)
            ]
        normalized = []
        for line in answer:
            if isinstance(line, str) and re.match(r'^Rank\d+:', line.strip()):
                normalized.append(re.sub(r'^Rank(\d+):(.*)$', r'\1. \2', line.strip()))
            else:
                normalized.append(line)
        return normalized

    def calculate(self, data, answer_name, number_list, fail_samples_path=None):
        result = np.zeros((3, 3))
        fail_samples = dict()

        for item in number_list:
            entry = data[item]
            if not isinstance(entry, dict) or not any(gk in entry for gk in self.GT_KEYS):
                continue

            ground_truth = self.get_ground_truth(entry)
            key = self.resolve_answer_key(entry, answer_name)
            answer = self.normalize_answer(entry[key], key)

            success_rate, mrr, _map = self.evaluate_(ground_truth, answer)
            result += success_rate, mrr, _map

            if not success_rate[-1]:
                fail_samples[item] = entry

        if fail_samples_path is not None:
            self.write_json(fail_samples_path, fail_samples)

        return result
