# Training data

`names-train.txt` and `names-valid.txt` are the course word list for Part III: 5,163 first names, one per line, in lower case, split at random into a training set (90%) and a held-out set (10%).

The names come from the US Census Bureau's 1990 name frequency files (`dist.female.first` and `dist.male.first`), which are public-domain works of the US government. Train only on `names-train.txt`: the grader measures your model on `names-valid.txt`.
