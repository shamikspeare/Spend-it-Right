"""Where every figure comes from. The brief: use public data you are allowed to use and say where it came from; every figure comes from our models, our data or the manager; label simulated figures.
Each fact shown to a manager carries one of these ids, and the page can open the entry behind it."""
YT='https://developers.google.com/youtube/v3';PRICE=['https://payoutsetu.com/blog/how-to-quote-creator-deals-pricing-benchmarks','https://zapplrmedia.com/blog/indian-creator-pricing-benchmark-2026','https://upgrowth.in/influencer-marketing-pricing-india-2026/','https://www.identitykit.in/blog/influencer-rate-card-india-2026']
SOURCES={
'manager':dict(name='You',what='A figure you gave in this chat.',simulated=False,links=[]),
'views_model':dict(name='Influencer Intel',what='Our own model, trained on real YouTube videos. The range is meant to hold 8 times out of 10; on later videos from 28 October 2026 it held 75 to 84% of the time.',simulated=False,links=[YT]),
'plan_range':dict(name='Range for the whole plan',what='Adds up the creators\' own ranges, assuming part of any miss is shared. On rebuilt plans for 28 September and 28 October 2026 it held about 8 times out of 10. The settings were chosen on those same dates.',simulated=False,links=[]),
'trend_model':dict(name='Trend Scout',what='Amazon\'s Chronos-3 forecast of how many videos creators will make on a topic in the next 6 weeks. It says nothing about views.',simulated=False,links=['https://huggingface.co/amazon','https://github.com/amazon-science/chronos-forecasting',YT]),
'auditor':dict(name='Campaign Auditor',what='Our checks on views, likes, comments and growth. A flag means something to check, never an accusation.',simulated=False,links=[YT,'https://returnyoutubedislike.com','https://huggingface.co/datasets/labofsahil/sponsorblock-dataset','https://huggingface.co/datasets/ScriptSmith/sponsorblock-youtube-metadata-2024']),
'youtube':dict(name='YouTube public counts',what='Public views, likes, comments and subscribers, read on 27 December 2026.',simulated=False,links=[YT]),
'simulated_price':dict(name='Simulated price',what='Not a real quote. Our price model follows published Indian rate guides.',simulated=True,links=PRICE),
'calculation':dict(name='Calculation',what='Worked out by the planner from the other figures. Totals that include prices are simulated too.',simulated=False,links=[]),
'tests':dict(name='Our tests on later posts',what='Models trained on older posts and scored on newer ones, 28 September and 28 October 2026. Prices in the plan test were simulated.',simulated=False,links=[]),
'growth_curve':dict(name='How views build up',what='In our data a long video has about 79% of its 30-day views after 7 days, and a Short about 80%.',simulated=False,links=[YT])}
def used(ids):return [dict(id=i,**SOURCES[i]) for i in SOURCES if i in set(ids)]
