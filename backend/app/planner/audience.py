"""Who the manager wants to reach -> which channel audiences count. Each channel has one estimated main audience, read from its video titles.
'students' there means study and exam channels, so a skincare brand for college students must also look at young-adult channels; without this the plan would almost be empty (1 of 70 skincare creators)."""
WIDE={'kids':('kids','families'),'students':('students','young_adults'),'professionals':('professionals','young_adults'),'young_adults':('young_adults',),'families':('families',),'patients':('patients',)}
def channels(audience):return tuple(dict.fromkeys(w for a in audience for w in WIDE[a]))
