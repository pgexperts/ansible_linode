#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list entities associated with a specific
ACLP Monitor Service Alert Definition.
NOTE: This module is under v4beta."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    alert_definition_entities_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="Alert Definition Entities",
    result_field_name="alert_definition_entities",
    endpoint_template="/monitor/services/{service_type}/alert-definitions/{id}/entities",
    result_docs_url="TODO",
    examples=docs.specdoc_examples,
    result_samples=docs.result_alert_definition_entities_samples,
    requires_beta=True,
    params=[
        ListModuleParam(
            display_name="Service Type",
            name="service_type",
            type=FieldType.string,
        ),
        ListModuleParam(
            display_name="Alert Definition",
            name="id",
            type=FieldType.integer,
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
- List and filter on Alert Definition Entities.
- WARNING! This module makes use of beta endpoints and requires the C(api_version)
  field be explicitly set to C(v4beta).
module: monitor_alert_definition_entities_list
notes: []
options:
  count:
    description:
    - The number of Alert Definition Entities to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Alert Definition Entities.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](TODO).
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
  id:
    description:
    - The parent Alert Definition for the Alert Definition Entities.
    required: true
    type: int
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Alert Definition Entities in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Alert Definition Entities by.
    required: false
    type: str
  service_type:
    description:
    - The parent Service Type for the Alert Definition Entities.
    required: true
    type: str
requirements:
- python >= 3
short_description: List and filter on Alert Definition Entities. WARNING! This module
  makes use of beta endpoints and requires the C(api_version) field be explicitly
  set to C(v4beta).
"""
EXAMPLES = r"""
- name: List all entities for a specific alert definition
  linode.cloud.monitor_alert_definition_entities_list:
    service_type: dbaas
    id: 12345
    api_version: v4beta
"""
RETURN = r"""
alert_definition_entities:
  description: The returned Alert Definition Entities.
  elements: dict
  returned: always
  sample:
  - - id: '1'
      label: mydatabase-1
      type: dbaas
      url: /v4/databases/mysql/instances/1
    - id: '2'
      label: mydatabase-2
      type: dbaas
      url: /v4/databases/mysql/instances/2
    - id: '3'
      label: mydatabase-3
      type: dbaas
      url: /v4/databases/mysql/instances/3
  type: list
"""

if __name__ == "__main__":
    module.run()
