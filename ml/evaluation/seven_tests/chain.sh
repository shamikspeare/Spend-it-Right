cd /tmp/w/as; python checks.py; python score.py; python detector.py; python train_detector.py; python judge.py; echo AUD_DONE
cd /tmp/w; python eng_sep.py; python trend_sep.py; python shcat.py > shcat.log 2>&1; python mood.py 2026-12-28 mood_now.csv > mood.log 2>&1; python mood.py 2026-10-28 mood_oct.csv >> mood.log 2>&1; python mood.py 2026-09-28 mood_sep.csv >> mood.log 2>&1; echo CHAIN_DONE
