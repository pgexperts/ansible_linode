#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list ACLP Monitor Service Alert Definitions.
NOTE: This module is under v4beta."""

from typing import Any, Dict

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    alert_definitions_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    api_filter_constructor_for_aclp_monitor_services,
)


def custom_api_filter_constructor(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Customize a filter string for listing Monitor Service Alert Definitions,
    because on the API side only the `+and` and `+or` operators are supported,
    and you can't nest filter operators.
    """
    if params.get("order_by") is not None or params.get("order") is not None:
        module.warn(
            "order or order_by is currently not supported in "
            "listing the alert definitions, "
            "and will be ignored if provided. "
            "Please refer to the API documentation for more information."
        )

    return api_filter_constructor_for_aclp_monitor_services(params)


module = ListModule(
    result_display_name="Alert Definitions",
    result_field_name="alert_definitions",
    endpoint_template="/monitor/alert-definitions",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-alert-definitions",
    examples=docs.specdoc_examples,
    result_samples=docs.result_alert_definitions_samples,
    requires_beta=True,
    custom_api_filter_constructor=custom_api_filter_constructor,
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
- List and filter on Alert Definitions.
- WARNING! This module makes use of beta endpoints and requires the C(api_version)
  field be explicitly set to C(v4beta).
module: monitor_services_alert_definition_list
notes: []
options:
  count:
    description:
    - The number of Alert Definitions to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Alert Definitions.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-alert-definitions).
        required: true
        type: str
      values:
        description:
        - A list of values to allow for this field.
        - Fields will pass this filter if at least one of these values matches.
        elements: str
        required: true
        type: list
    type: list
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Alert Definitions in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Alert Definitions by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Alert Definitions. WARNING! This module makes
  use of beta endpoints and requires the C(api_version) field be explicitly set to
  C(v4beta).
"""
EXAMPLES = r"""
- name: List all of available alert definitions to the account
  linode.cloud.monitor_services_alert_definition_list:
    api_version: v4beta
"""
RETURN = r"""
alert_definitions:
  description: The returned Alert Definitions.
  elements: dict
  returned: always
  sample:
  - - alert_channels:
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
  type: list
"""

if __name__ == "__main__":
    module.run()
