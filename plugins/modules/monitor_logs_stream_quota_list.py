#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all the functionality for listing Monitor Logs Stream quotas."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_stream_quota_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Monitor Logs Stream Quotas",
    result_field_name="stream_quotas",
    endpoint_template="/monitor/streams/quotas",
    examples=docs.specdoc_examples,
    result_samples=docs.result_stream_quotas_samples,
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
- List Monitor Logs Stream Quotas.
module: monitor_logs_stream_quota_list
notes: []
options:
  count:
    description:
    - The number of Monitor Logs Stream Quotas to return.
    - If undefined, all results will be returned.
    required: false
    type: int
requirements:
- python >= 3
short_description: List Monitor Logs Stream Quotas.
"""
EXAMPLES = r"""
- name: List all available monitor logs stream quotas for the account
  linode.cloud.monitor_logs_stream_quota_list: {}
"""
RETURN = r"""
stream_quotas:
  description: The returned Monitor Logs Stream Quotas.
  elements: dict
  returned: always
  sample:
  - - description: Current number of audit logs streams per account
      quota_id: aclp_audit_logs_streams
      quota_limit: 5
      quota_name: Number of Audit Logs Streams
      quota_type: logs_streams_aclp_audit_logs_streams
    - description: Current number of LKE audit logs streams per account
      quota_id: aclp_lke_audit_logs_streams
      quota_limit: 10
      quota_name: Number of LKE Audit Logs Streams
      quota_type: logs_streams_aclp_lke_audit_logs_streams
  type: list
"""

if __name__ == "__main__":
    module.run()
