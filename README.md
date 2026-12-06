# Rail Service Brief

An urban rail portfolio demo that turns a fictional evening timetable into evidence for a passenger-service summary. It uses a small CSV for one platform, route, direction, and service day. Times follow the [GTFS Schedule time format](https://gtfs.org/documentation/schedule/reference/#field-types), including service-day times after midnight.

## Run

`python brief.py departures.csv`

The sample has four scheduled departures, a maximum scheduled gap of 15 minutes, and service extending to 00:20 the next day. Each gap has an evidence ID and cites the trip IDs at both ends. A scheduled headway describes time between planned trains. It cannot establish actual waiting times or delays.

## AI integration

The command emits a JSON evidence bundle and a draft prompt for an AI model. Ask the model to summarize only the evidence and cite the evidence IDs. The program calculates the headways locally and makes no model calls. An operator could compare draft claims with the evidence before publishing passenger information.

Possible extensions include reading active trips from a complete GTFS feed, separating directions and platforms, and comparing scheduled service across published timetable revisions.
