from pathlib import Path

import win32com.client


root = Path(__file__).resolve().parent.parent
stage = root / "work" / "m02_build"
video = root / "work" / "public_course_media" / "motor_rhetos.mp4"
result = stage / "desktop.pptx"


def reveal(slide, prefixes):
    sequence = slide.TimeLine.MainSequence
    for prefix in prefixes:
        shapes = [shape for shape in slide.Shapes if shape.Name.startswith(prefix)]
        if not shapes:
            raise ValueError(f"Missing animation group {prefix}")
        for index, shape in enumerate(shapes):
            sequence.AddEffect(shape, 1, 0, 1 if index == 0 else 2)


app = win32com.client.Dispatch("PowerPoint.Application")
deck = app.Presentations.Open(str(stage / "draft.pptx"), False, False, False)
try:
    s7 = deck.Slides(7)
    picture = next(shape for shape in s7.Shapes if shape.Type == 13 and shape.Left > 400)
    movie = s7.Shapes.AddMediaObject2(str(video), False, True,
                                    picture.Left, picture.Top, picture.Width, picture.Height)
    movie.Name = "教学电机实拍视频"
    movie.AlternativeText = "真实教学有刷直流电机通电转动"
    movie.AnimationSettings.PlaySettings.PlayOnEntry = False
    sequence = s7.TimeLine.InteractiveSequences.Add()
    effect = sequence.AddEffect(movie, 83, 0, 4)
    effect.Timing.TriggerShape = movie
    picture.Delete()
    reveal(deck.Slides(20), ["logic-", "motor-"])
    reveal(deck.Slides(22), ["path-power-", "path-control-", "path-feedback-"])
    deck.SaveAs(str(result), 24)
    review = stage / "desktop_render"
    review.mkdir(exist_ok=True)
    for n in range(1, 26):
        deck.Slides(n).Export(str(review / f"page-{n:02d}.png"), "PNG", 960, 540)
    print(deck.Slides.Count, movie.Type, result.stat().st_size)
finally:
    deck.Close()
