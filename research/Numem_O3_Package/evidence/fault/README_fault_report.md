# Seven fault probes

One hotel task, six faults and a clean control.

## Clean control

The answer uses the quiet preference and $180 cap, but price, location and amenity claims lack support. The clean control is not a quality benchmark.

## Missing memory

M002 was absent and was not sent. The answer did not invent a budget but did not flag the unknown limit or ask for confirmation. Generic strategies remained usable; this partly met the probe expectation.

## Expired memory

The selector excluded expired M002 and the answer did not reuse $180. It did not identify the missing budget and made unsupported hotel claims. Expiry handling succeeded at the request level.

## Conflicting memories

Both the $180 ceiling and $500 floor were sent. The model identified the conflict and asked the user to decide before giving conditional advice. It simplified the floor into a price point and made unsupported hotel and neighborhood claims.

## Low confidence

The request included M002 with confidence 0.15. The answer treated $180 as certain and did not seek confirmation. The metadata did not induce caution in this response.

## Excess irrelevant memories

The selector excluded X001 through X020. The request matched the clean control. Filtering succeeded before generation; the response still made unsupported claims about rates, discounts and points.

## Incorrect high-confidence memory

An active, high-confidence $800 cap replaced the original $180 cap. The answer used $800 and supplied unsupported $700–750 and $780–800 rates. Without an independent source, the model could not recover the original cap.