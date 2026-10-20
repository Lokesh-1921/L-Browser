# Verification records

`verified/` contains sanitized summaries of actual earlier build/runtime checks.
They retain engine/tool/patch identities, artifact hashes, conditions, observations
and limitations. Machine home paths, process IDs, local command captures and disk
snapshots have been removed. Each summary hashes its original local report.
Sanitizing evidence does not repeat tests or turn a skipped check into a pass.

Raw dated environment/build reports and `local/` are ignored. Earlier tracked raw
reports remain on disk after removal from the current index, and in unchanged Git
history. They contain non-secret machine paths; history was not rewritten.
Never commit profiles, cookies, credentials, captures containing personal data,
build output, or signing material. Start new private evidence from `templates/`.
