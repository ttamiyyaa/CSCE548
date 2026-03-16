from dal import update_submission_score

submission_id = 25
new_score = 95

rows = update_submission_score(submission_id, new_score)
print("rows updated:", rows)
