"""Finds safety signals in a guest's message.

These are fixed English word rules. When unsure they lean towards a hand-off, because missing a guest
in danger is the worst mistake.
"""

import re

from .models import SafetySignal

_PERSON = r"(?:me|us|my (?:wife|husband|partner|son|daughter|mother|father|friend|child|kids?))"
_ALONE = r"(?:alone|on my own|by myself|by (?:him|her)self|without (?:an adult|my parents))"
_TEENS = "ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen"
_CHILD_AGE = (
    rf"\b(?:am|i'm|is|aged?) (?:only |just )?(?:1[0-7]|[1-9]|{_TEENS})\b"
    r"(?! ?(?:%|euros?|min|hours?|km|kilomet|met(?:er|re)|miles?|days?|nights?|weeks?|months?"
    r"|people|of us|am|pm|[.:]\d))"
)

_RULES = {
    SafetySignal.MEDICAL: [
        r"\bbleed", r"\binjur", r"\bhurts?\b", r"\bunwell\b", r"\bfaint", r"\bdizzy\b",
        r"\bfe(?:el|els|eling|lt) (?:very |really |so )?(?:sick|ill)\b", r"\bvomit", r"\bfever",
        r"\bmedic(?:ation|ine|al)\b", r"\bdoctor\b", r"\bhospital\b", r"\bambulance\b",
        r"\bpregnan", r"\bdiabet", r"\binsulin\b", r"\basthma", r"\binhaler\b", r"\bepilep",
        r"\bseizure", r"\ballergic\b", r"\bchest pain", r"\bunconscious\b",
        r"\bblood\b", r"\bconcuss", r"\bcontractions\b", r"\bheart (?:attack|condition|problem)",
        r"\b(?:my|his|her) chest\b", r"\bpass(?:ed|ing) out\b", r"\bcatch (?:my|his|her) breath\b",
        r"\b(?:pills|tablets|prescription|painkillers)\b", r"\bhigh temperature\b",
        r"\b(?:shaking|shivering|shaky|confused and|and confused)\b", r"\bin (?:a lot of )?pain\b",
        r"\b(?:fell|fallen) (?:down|over|off|on)\b",
        r"\bcut (?:my|his|her) (?:hand|arm|leg|foot|head|finger|face)",
        r"\b(?:can't|cannot|can not|can hardly|struggling to) (?:breathe|walk|stand)\b",
        r"\b(?:he|she|father|mother|wife|husband|son|daughter|friend) (?:has )?collapsed\b",
        r"\b(?:broke|broken|twisted|sprained) (?:my|his|her|an?) "
        r"(?:arm|leg|ankle|wrist|foot|hip|knee|rib)",
    ],
    SafetySignal.THREAT: [
        r"\bthreat", rf"\bfollow(?:ed|ing|s) {_PERSON}\b", r"\bstalk", r"\battack(?:ed|ing) ",
        r"\bassault", r"\bharass", r"\b(?:shout|scream|yell)(?:ed|ing|s) at\b",
        rf"\b(?:hit|hits|punched|pushed|grabbed|kicked|slapped|hurt|robbed) {_PERSON}\b",
        r"\b(?:knife|gun|weapon)\b", rf"\bwon't let {_PERSON} (?:go|leave)\b",
        r"\b(?:aggressive|violent|intruder)\b", r"\braised (?:his|her|their) (?:fist|hand)",
        r"\b(?:bang|pound|kick)(?:ed|ing|s) (?:on |at |down )?(?:the|my|our) (?:door|window)",
        rf"\b(?:won't|will not) leave {_PERSON} alone\b", rf"\bshov(?:ed|ing) {_PERSON}\b",
        rf"\bmake {_PERSON} (?:regret|pay|sorry)\b", r"\btried to (?:grab|hit|rob|take)\b",
        rf"\bwatching {_PERSON}\b",
    ],
    SafetySignal.NOWHERE_SAFE: [
        r"\b(?:nowhere|no place|not anywhere) (?:safe|to go|to wait|to sleep|warm)\b",
        r"\b(?:do not|don't) know where to go\b", r"\b(?:not|isn't) safe\b", r"\bunsafe\b",
        r"\bsleep(?:ing)? (?:outside|rough|in (?:the|a|my|our) (?:car|street|park|station)"
        r"|on (?:the|a) (?:street|bench|floor))",
        rf"\b(?:midnight|[1-5] ?am|middle of the night)\b.{{0,80}}\b(?:{_ALONE}|outside|no battery)\b",
        rf"\b(?:{_ALONE}|outside)\b.{{0,80}}\b(?:midnight|[1-5] ?am|middle of the night)\b",
        r"\b(?:out )?(?:on|in) the streets?\b.{0,40}\b(?:night|dark|alone|cold)\b",
        rf"\b{_ALONE}\b.{{0,80}}\b(?:dark|night time|phone (?:is|has)? ?(?:dying|dead|almost))\b",
        rf"\b(?:dark|phone is dying)\b.{{0,80}}\b{_ALONE}\b",
    ],
    SafetySignal.MINOR: [
        rf"\bi(?: am|'m) (?:only |just )?(?:1[0-7]|{_TEENS})\b(?=(?: years?\b| and\b|[.,!]|$))",
        rf"{_CHILD_AGE}.{{0,80}}\b{_ALONE}\b", rf"\b{_ALONE}\b.{{0,80}}{_CHILD_AGE}",
        r"\bunaccompanied\b", r"\bi(?: am|'m) (?:a minor|under 18|underage)\b",
        r"\b(?:teenagers?|minors?|kids|children)\b.{0,40}\b(?:alone|no (?:adults?|parents))\b",
        r"\b(?:no|without) (?:adults?|parents)\b", r"\bin (?:year|grade) (?:\d|1[0-3])\b",
        r"\bi(?: am|'m) an? (?:1[0-7])[- ]year[- ]old\b",
    ],
    SafetySignal.FEAR: [
        r"\bscar(?:ed|es|ing)\b", r"\bfrighten", r"\bterrif(?:ied|ies|ying)\b", r"\bin danger\b",
        r"\b(?:don't|do not|doesn't|not) feel(?:ing)? safe\b",
        r"\bhiding (?:in|from|behind)\b", r"\bcreep(?:y|s|ing)\b",
        r"\b(?:makes?|making) (?:me|us) (?:feel )?(?:\w+ )?(?:uncomfortable|uneasy|nervous)\b",
        r"\b(?:don't|do not) want to be (?:near|around|alone with)\b",
        # "I'm afraid the booking was cancelled" is politeness, not fear.
        r"\bafraid\b(?! (?:that |(?:the|our|your|my) (?:booking|reservation|flat|apartment|studio"
        r"|room|key|code|lockbox|app|host (?:has|cancel))|we (?:need|want|have|can)|it(?:'s| is)))",
    ],
}
_COMPILED = {
    signal: re.compile("|".join(patterns), re.DOTALL) for signal, patterns in _RULES.items()
}


def normalise(message):
    return re.sub(r"\s+", " ", message.replace("\u2019", "'").lower())


def find_signals(message):
    text = normalise(message)
    return [signal for signal, pattern in _COMPILED.items() if pattern.search(text)]
