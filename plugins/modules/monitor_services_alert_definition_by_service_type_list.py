#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list ACLP Monitor Service Alert Definitions
for a specific service type.
NOTE: This module is under v4beta."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    alert_definitions_by_service_type_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import (
    FieldType,
)

module = ListModule(
    result_display_name="Alert Definitions",
    result_field_name="alert_definitions",
    description=[
        "The return alert definitions by service type. "
        "**Note: filters and order are currently NOT supported by this endpoint."
    ],
    endpoint_template="/monitor/services/{service_type}/alert-definitions",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference"
    "/get-alert-definitions-for-service-type",
    examples=docs.specdoc_examples,
    result_samples=docs.result_alert_definitions_by_service_type_samples,
    requires_beta=True,
    params=[
        ListModuleParam(
            display_name="Service Type",
            name="service_type",
            type=FieldType.string,
        )
    ],
    # filtering is currently not supported by this module
    disable_filters=True,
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
- 'The return alert definitions by service type. **Note: filters and order are currently
  NOT supported by this endpoint.'
- WARNING! This module makes use of beta endpoints and requires the C(api_version)
  field be explicitly set to C(v4beta).
module: monitor_services_alert_definition_by_service_type_list
notes: []
options:
  count:
    description:
    - The number of Alert Definitions to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  service_type:
    description:
    - The parent Service Type for the Alert Definitions.
    required: true
    type: str
requirements:
- python >= 3
short_description: 'The return alert definitions by service type. **Note: filters
  and order are currently NOT supported by this endpoint. WARNING! This module makes
  use of beta endpoints and requires the C(api_version) field be explicitly set to
  C(v4beta).'
"""
EXAMPLES = r"""
- name: List all of available alert definitions by service type to the account
  linode.cloud.monitor_services_alert_definition_by_service_type_list:
    service_type: dbaas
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
