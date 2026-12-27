#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all the functionality for listing
history of a ACLP Monitor Service Logs Destination."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_destination_history as docs,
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
    result_display_name="Logs Destination History",
    result_field_name="logs_destination_history",
    endpoint_template="/monitor/streams/destinations/{id}/history",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-destination-history",
    examples=docs.specdoc_examples,
    result_samples=docs.result_logs_destination_history_samples,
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
- List and filter on Logs Destination History.
module: monitor_logs_destination_history
notes: []
options:
  count:
    description:
    - The number of Logs Destination History to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Logs Destination History.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-destination-history).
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
    - The parent ID for the Logs Destination History.
    required: true
    type: int
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Logs Destination History in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Logs Destination History by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Logs Destination History.
"""
EXAMPLES = r"""
- name: List all of the logs destination history for a logs destination
  linode.cloud.monitor_logs_destination_history:
    id: 12345
- name: List all of the logs destination history for a logs destination ordered by
    version
  linode.cloud.monitor_logs_destination_history:
    id: 12345
    order_by: version
    order: desc
"""
RETURN = r"""
logs_destination_history:
  description: The returned Logs Destination History.
  elements: dict
  returned: always
  sample:
  - - created: '2025-07-20 09:45:13'
      created_by: John Q. Linode
      details:
        access_key_id: 123
        bucket_name: primary-bucket
        host: primary-bucket-1.us-iad-12.linodeobjects.com
        path: audit-logs-logs
      id: 12345
      label: OBJ_logs_destination
      status: active
      type: akamai_object_storage
      updated: '2025-07-21 12:41:09'
      updated_by: Jane Q. Linode
      version: 2
    - created: '2025-07-21 10:30:15'
      created_by: Jane Q. Linode
      details:
        access_key_id: 456
        bucket_name: secondary-bucket
        host: secondary-bucket-1.us-iad-12.linodeobjects.com
        path: audit-logs-backup
      id: 12345
      label: OBJ_logs_backup_destination
      status: inactive
      type: akamai_object_storage
      updated: '2025-07-21 10:30:15'
      updated_by: Jane Q. Linode
      version: 1
  type: list
"""

if __name__ == "__main__":
    module.run()
