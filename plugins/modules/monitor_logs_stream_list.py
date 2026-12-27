#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all the functionality for listing Linode Monitor Logs Streams."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_stream_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    api_filter_for_aclp_logs_services,
)

module = ListModule(
    result_display_name="Monitor Logs Streams",
    result_field_name="streams",
    endpoint_template="/monitor/streams",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-streams",
    examples=docs.specdoc_examples,
    result_samples=docs.result_streams_samples,
    custom_api_filter_constructor=api_filter_for_aclp_logs_services,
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
- List and filter on Monitor Logs Streams.
module: monitor_logs_stream_list
notes: []
options:
  count:
    description:
    - The number of Monitor Logs Streams to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Monitor Logs Streams.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-streams).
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
    - The order to list Monitor Logs Streams in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Monitor Logs Streams by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Monitor Logs Streams.
"""
EXAMPLES = r"""
- name: List all logs streams
  linode.cloud.monitor_logs_stream_list: null
- name: List logs streams with active status
  linode.cloud.monitor_logs_stream_list:
    filters:
    - name: status
      values:
      - active
"""
RETURN = r"""
streams:
  description: The returned Monitor Logs Streams.
  elements: dict
  returned: always
  sample:
  - - created: '2025-03-20 01:41:09'
      created_by: John Q. Linode
      destinations:
      - details:
          access_key_id: '123'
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
      updated: '2025-03-20 01:41:09'
      updated_by: Jane Q. Linode
      version: 1
  type: list
"""

if __name__ == "__main__":
    module.run()
