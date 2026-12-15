Title — Counting totes at the wash tunnel

Topic — Using a photoelectric sensor to count reusable totes on a conveyor

Audience — Engineers setting up their first conveyor counter

Author intent — I commissioned the counter at the entrance to our tote washer. I want to tell a new engineer what I learned getting the count to agree with a hand tally.

Commissioning notes

- A beam crosses the infeed conveyor at the height of the handholds. An empty belt leaves the beam clear. The controller originally added one each time the beam went from clear to blocked.
- On the first run I tallied 200 totes by hand. The display read 217. I recorded the sensor signal and filmed the infeed. All 17 extra counts lined up with the beam shining through a handhold and then hitting the plastic behind it. Only some totes lined up with the beam that way.
- On that recording the beam stayed clear for 8 to 16 milliseconds through a handhold. The shortest clear stretch between two separate totes was 48 milliseconds.
- I used a timer in the controller to debounce the signal. The first interruption still counts immediately. The counter then ignores further interruptions until the beam has been continuously clear for 24 milliseconds. If the beam is blocked sooner, the timer resets. I picked 24 because it exceeded the longest handhold opening and left half the shortest observed gap to spare.
- I replayed the first recording through the revised logic and got 200. I also ran another 200 totes down the line and got 200 on both the display and my tally. Both runs used the same belt speed and tote model. We haven't tested other speeds, spacing rules or tote designs. A real gap shorter than the timer setting would merge two totes into one count.
