import json
import os
import re
import yaml
import openai
import numpy as np


class Tool:
    rank = [3, 5, 10]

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

        if re.search(r'-\s*\w+\s*\([^()]*\)', text):
            text = text.replace("-", ".")
        elif "->" not in text:
            text = re.sub(r'-.*', '', text)
        text = re.sub(r'^\s*\d+\.\s*', '', text)
        text = re.sub(r'\s+', '', text)
        text = re.sub(r':.*$', '', text)
        # text = re.sub(r'\.\s*<.*?>', '', text)

        return text

    def api_key(self, text):
        method = self.remove_parentheses_with_args(self.remove_unnecessary_str(text))
        owner, _, name = method.rpartition(".")
        if owner and (name in ("<init>", "__init__") or
                      (name and name[0].isupper() and name == owner.split(".")[-1])):
            return owner + ".<init>"
        return method

    def evaluate_(self, ground_truth, answer):
        relevant = {self.api_key(api) for api in ground_truth}
        relevant.discard("")
        scores = np.zeros((3, len(self.rank)))
        success, mrr, average_precision = scores
        if not relevant:
            return list(scores)

        # Each displayed rank has one slot, even if the model repeats a number.
        ranked = {}
        for line in answer:
            match = re.match(r"^\s*(\d+)\.", line)
            if match:
                rank = int(match.group(1))
                if 1 <= rank <= max(self.rank):
                    ranked.setdefault(rank, self.api_key(line))

        hits = set()
        for rank, api in sorted(ranked.items()):
            if api not in relevant or api in hits:
                continue
            hits.add(api)
            for i, cutoff in enumerate(self.rank):
                if rank <= cutoff:
                    success[i] = 1
                    if len(hits) == 1:
                        mrr[i] = 1 / rank
                    average_precision[i] += len(hits) / rank

        average_precision /= len(relevant)
        return list(scores)

    def print_result(self, evaluate_result, length):
        evaluate_result /= length
        evaluate_result = np.round(evaluate_result, 3)
        for i in range(3):
            print(f"TOP{self.rank[i]} Success Rate: {evaluate_result[0][i]}," + " " +
                  f" MRR: {evaluate_result[1][i]}, MAP: {evaluate_result[2][i]}")

    def calculate(self, data, answer_name, number_list, fail_samples_path=None):
        result = np.zeros((3, 3))
        fail_samples = dict()

        for item in number_list:
            ground_truth = data[item]["GroundTruth"]
            answer = data[item][answer_name]

            success_rate, mrr, _map = self.evaluate_(ground_truth, answer)
            result += success_rate, mrr, _map

            if not success_rate[-1]:
                fail_samples[item] = data[item]

        if fail_samples_path is not None:
            self.write_json(fail_samples_path, fail_samples)

        return result
