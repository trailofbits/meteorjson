# SPDX-License-Identifier: (Apache-2.0 OR MIT)
# Copyright Eric Jolibois (2022), ijl (2023)

import meteorjson

meteorjson.JSONDecodeError(msg="the_msg", doc="the_doc", pos=1)

meteorjson.dumps(meteorjson.Fragment(b"{}"))
