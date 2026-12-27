#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a ACLP Monitor Service Alert Definition.
NOTE: This module is under v4beta."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    alert_definition_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleParam,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import AlertDefinition

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="Alert Definition",
        field_name="alert_definition",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-alert-definition",
        samples=docs.result_alert_definition_samples,
    ),
    params=[
        InfoModuleParam(
            display_name="Service Type",
            name="service_type",
            type=FieldType.string,
        )
    ],
    attributes=[
        InfoModuleAttr(
            name="id",
            display_name="ID",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                AlertDefinition, params.get("id"), params.get("service_type")
            )._raw_json,
        ),
    ],
)

SPECDOC_META = module.spec

DOCUMENTATION = r"""
author:
- Luke Murphy (@decentral1se)
- Charles Kenney (@charliekenney23)
- Phillip Campbell (@phillc)
- Lena Garber (@lbgarber)
- Jacob Riddle (@jriddle)
- Zhiwei Liang (@zliang)
- Ye Chen (@yechen)
- Youjung Kim (@ykim)
- Vinay Shanthegowda (@vshanthe)
- Erik Zilber (@ezilber)
description:
- Get info about a Linode Alert Definition.
module: monitor_services_alert_definition_info
notes: []
options:
  id:
    description:
    - The ID of the Alert Definition to resolve.
    required: true
    type: int
  service_type:
    description:
    - The ID of the Service Type for this resource.
    required: true
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Alert Definition.
"""
EXAMPLES = r"""
- linode.cloud.monitor_services_alert_definition_info:
    service_type: dbaas
    id: 12345
    api_version: v4beta
"""
RETURN = r"""
alert_definition:
  description: The returned Alert Definition.
  returned: always
  sample:
  - alert_channels:
    - id: 10000
      label: Read-Write Channel
      type: email
      url: /monitor/alert-channels/10000
    class: alert
    created: '2024-01-01T00:00:00'
    description: A test alert for dbaas service
    entities:
      count: 1
      has_more_resources: false
      url: /monitor/services/dbaas/alert-definitions/12345/entities
    group_by:
    - entity_id
    id: 12345
    label: Test Alert for DBAAS
    regions: []
    rule_criteria:
      rules:
      - aggregate_function: avg
        dimension_filters:
        - dimension_label: node_type
          label: Node Type
          operator: eq
          value: primary
        label: High CPU Usage
        metric: cpu_usage
        operator: gt
        threshold: 90
        unit: percent
    scope: entity
    service_type: dbaas
    severity: 1
    status: active
    trigger_conditions:
      criteria_condition: ALL
      evaluation_period_seconds: 300
      polling_interval_seconds: 60
      trigger_occurrences: 3
    type: user
    updated: '2024-01-01T00:00:00'
    updated_by: tester
  type: dict
"""

if __name__ == "__main__":
    module.run()
