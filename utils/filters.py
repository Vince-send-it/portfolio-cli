def parse_filter_args(args):
    filter_label = None
    min_score = None
    top_n = 10

    for i, arg in enumerate(args):
        if arg == "--label" and i + 1 < len(args):
            filter_label = args[i + 1]
        elif arg == "--min-score" and i + 1 < len(args):
            min_score = float(args[i + 1])
        elif arg == "--top" and i + 1 < len(args):
            top_n = int(args[i + 1])

    return {
        "filter_label": filter_label,
        "min_score": min_score,
        "top_n": top_n,
    }
