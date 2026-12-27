#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all the functionality for listing history of Monitor Logs Streams."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_stream_history as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    api_filter_for_aclp_logs_services,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="Logs Stream History",
    result_field_name="logs_stream_history",
    endpoint_template="/monitor/streams/{id}/history",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-stream-history",
    examples=docs.specdoc_examples,
    result_samples=docs.result_streams_samples,
    custom_api_filter_constructor=api_filter_for_aclp_logs_services,
    params=[
        ListModuleParam(
            display_name="ID",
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
- List and filter on Logs Stream History.
module: monitor_logs_stream_history
notes: []
options:
  count:
    description:
    - The number of Logs Stream History to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Logs Stream History.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-stream-history).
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
    - The parent ID for the Logs Stream History.
    required: true
    type: int
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Logs Stream History in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Logs Stream History by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Logs Stream History.
"""
EXAMPLES = r"""
- name: List all logs stream history for a stream
  linode.cloud.monitor_logs_stream_history:
    id: 12345
- name: List logs stream history for a stream and order by version
  linode.cloud.monitor_logs_stream_history:
    id: '{{ stream_creation.stream.id }}'
    order_by: version
    order: desc
"""
RETURN = r"""
logs_stream_history:
  description: The returned Logs Stream History.
  elements: dict
  returned: always
  sample:
  - - created: '2025-03-20T01:41:09'
      created_by: John Q. Linode
      destinations:
      - details:
          access_key_id: 123
          bucket_name: primary-bucket
          host: primary-bucket-1.us-iad-12.linodeobjects.com
          path: audit-logs
        id: 12345
        label: OBJ_logs_destination
        type: akamai_object_storage
      id: 12345
      label: AuditLog-config
      status: active
      type: audit_logs
      updated: '2025-03-20T01:41:09'
      updated_by: Jane Q. Linode
      version: 1
  type: list
"""

if __name__ == "__main__":
    module.run()
