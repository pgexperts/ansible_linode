#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all the functionality for listing ACLP Monitor Service Logs Destinations."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_destination_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    api_filter_for_aclp_logs_services,
)

module = ListModule(
    result_display_name="Logs Destinations",
    result_field_name="logs_destinations",
    endpoint_template="/monitor/streams/destinations",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-destinations",
    examples=docs.specdoc_examples,
    result_samples=docs.result_logs_destinations_samples,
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
- List and filter on Logs Destinations.
module: monitor_logs_destination_list
notes: []
options:
  count:
    description:
    - The number of Logs Destinations to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Logs Destinations.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-destinations).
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
    - The order to list Logs Destinations in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Logs Destinations by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Logs Destinations.
"""
EXAMPLES = r"""
- name: List all of available logs destinations to the account
  linode.cloud.monitor_logs_destination_list: {}
- name: List all of available logs destinations to the account with label filter
  linode.cloud.monitor_logs_destination_list:
    filters:
    - name: label
      values:
      - my_logs_destination_label
"""
RETURN = r"""
logs_destinations:
  description: The returned Logs Destinations.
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
    - created: '2025-07-20T10:15:19'
      created_by: John Q. Linode
      details:
        authentication:
          details:
            basic_authentication_password: p@$$w0Rd
            basic_authentication_user: John_Q
          type: basic
        client_certificate_details: {}
        content_type: application/json
        custom_headers:
        - name: Cache-Control
          value: max-age=0
        data_compression: gzip
        endpoint_url: https://my-site.com/log-storage/database-info
      id: 12346
      label: custom_logs_destination
      type: custom_https
      updated: '2025-07-20T10:15:19'
      updated_by: John Q. Linode
      version: 1
  type: list
"""

if __name__ == "__main__":
    module.run()
