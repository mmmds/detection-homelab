import sys
import requests
import subprocess
import yaml


def submit_rule(rule_title, rule_id, query):
  body = {
    "name": rule_title,
    "params": {
      "size": 0,
      "esqlQuery": {
        "esql": query
      },
      "threshold": [
        0
      ],
      "timeField": "@timestamp",
      "searchType": "esqlQuery",
      "timeWindowSize": 2,
      "timeWindowUnit": "m",
      "thresholdComparator": ">"
    },
    "actions": [
    ],
    "consumer": "observability",
    "schedule": {
      "interval": "1m"
    },
    "rule_type_id": ".es-query"
  }
  r = requests.post(f"http://localhost:8833/api/alerting/rule/{rule_id}", json=body, auth=("elastic", "changeme"), headers={"kbn-xsrf": "true"})
  return r


def sigma_convert(rule_file, pipeline_file):
  result = subprocess.run(["sigma", "convert", "-t", "elasticsearch", "--target", "esql", "-p", pipeline_file, rule_file], capture_output=True, text=True)
  query = result.stdout.strip()
  return query


def read_rule_title(rule_file):
  with open(rule_file, "r") as f:
    data = yaml.safe_load(f)
    return data.get("title"), data.get("id")


rule_file = sys.argv[1]
pipeline_file = sys.argv[2]
query = sigma_convert(rule_file, pipeline_file)
rule_title, rule_id = read_rule_title(rule_file)
response = submit_rule(rule_title, rule_id, query)
print(response)