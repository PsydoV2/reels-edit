# shader-looks

The first 12 `AE.shader` looks on one 1080x1920 sheet, 8 s, with keyed reveals (dots pulse, halftone and dither resolving,
fluted glass sliding in, pixelate resolving, a ripple through a receipt). The two pictures are drawn in code, so it runs as
it is. Copy the folder into a project first, then:

    bash ~/.claude/skills/motion-toolkit/scripts/vendor.sh .
    npx --yes hyperframes@0.10.41 snapshot --at 1.6,2.4 --no-end
