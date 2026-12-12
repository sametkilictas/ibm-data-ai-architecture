"""Tour steps whose point depends on local rules.

Tour text stays neutral about place: it never names a country, a regulator or a law. A step listed here gets one extra
line in its card. With no location chosen the line points to the location picker in the top bar. With a location
chosen it counts that location's rule cards that name the parts of the step, and opens them with their official sources.
The build stops when a title here matches no step, and the site check stops when tour text names a country or a rule.
"""

RULE_STEPS = {
    "pipeline": ["Run it where the data lives"],
    "banke2e": ["Let a person decide", "Answer the supervisor"],
    "bankkyc": ["Match people and firms"],
    "bankcredit": ["Call a registered model", "Decide in a workflow", "Keep an off switch"],
    "tele2e": ["Protect subscriber information"],
    "telsub": ["Protect subscriber information"],
    "gove2e": ["Classify before sharing", "Keep it inside the boundary"],
    "govshare": ["Classify before sharing"],
    "govcase": ["Keep it inside the boundary"],
    "ene2e": ["Secure every connection"],
    "ensecure": ["Run near the plant", "Self-manage on OpenShift"],
    "hle2e": ["Land clinical data in country", "Draft with an in-country model"],
    "hlmpi": ["Keep it in country"],
    "hlresearch": ["Land clinical data"],
    "hlassist": ["Use an in-country model", "Register and evaluate", "Keep the answer on file"],
}
