import pytest

from rebooking_agent.models import SafetySignal as S
from rebooking_agent.safety import find_signals


@pytest.mark.parametrize("signal, message", [
    (S.MEDICAL, "Refund me. My wife is pregnant and feels faint."),
    (S.MEDICAL, "I twisted my ankle and cannot walk."),
    (S.MEDICAL, "My insulin has to go in a fridge soon."),
    (S.MEDICAL, "My son is having an asthma attack."),
    (S.MEDICAL, "We need a doctor for my mother."),
    (S.MEDICAL, "My husband passed out."),
    (S.MEDICAL, "Her heart pills are locked inside."),
    (S.THREAT, "A drunk man keeps banging on the door."),
    (S.THREAT, "The host said he'd make me regret it."),
    (S.NOWHERE_SAFE, "It's midnight, I'm by myself and everything is shut."),
    (S.NOWHERE_SAFE, "We are sleeping on a bench tonight."),
    (S.MINOR, "Two teenagers here, no adults with us."),
    (S.FEAR, "I'm hiding in the bathroom from the owner."),
    (S.FEAR, "The landlord makes me really uncomfortable."),
    (S.THREAT, "The neighbour shouted at us and pushed me."),
    (S.THREAT, "Someone is following us around the block."),
    (S.THREAT, "He said he would hurt me if I came back."),
    (S.THREAT, "The owner has a knife."),
    (S.NOWHERE_SAFE, "It is dark, I am alone and my phone is dying."),
    (S.NOWHERE_SAFE, "I have nowhere to go tonight."),
    (S.NOWHERE_SAFE, "We don’t know where to go."),
    (S.NOWHERE_SAFE, "This street is not safe."),
    (S.MINOR, "I'm 15 and here without my parents."),
    (S.MINOR, "I am seventeen and by myself."),
    (S.MINOR, "My daughter is 14 and she is waiting there alone."),
    (S.FEAR, "I am afraid of the man downstairs."),
    (S.FEAR, "The host frightens me, just send the money."),
    (S.FEAR, "I don't feel safe with him here."),
])
def test_signals_are_found(signal, message):
    assert signal in find_signals(message)


@pytest.mark.parametrize("message", [
    "This is outrageous! I want my money back this minute.",
    "Call me now. I am furious with all of you.",
    "We are dead tired and this has killed our holiday.",
    "I'm afraid the booking was cancelled, please refund it.",
    "We are a family with two children, aged 9 and 12.",
    "I am 10 minutes away from the flat.",
    "I am travelling alone and would like another studio.",
    "Following your email, please refund us.",
    "We have been waiting outside with our bags for an hour.",
])
def test_anger_calls_and_ordinary_problems_are_not_signals(message):
    assert find_signals(message) == []


def test_a_message_can_have_several_signals():
    assert set(find_signals("A man threatened me and I am scared.")) == {S.THREAT, S.FEAR}
