#!/bin/sh
# Validate the course directories touched by the given paths with course-kit.
#
# Usage: scripts/validate-changed-courses.sh <path> [<path> ...]
#   Paths are repo-relative (e.g. courses/tarot/course.yaml or courses/tarot).
#   Only courses/<slug> directories are checked; other paths are ignored.
#
# Rules:
#   - course-kit must be on PATH (pip install "coursekit @ git+https://github.com/AdvancedScientificResearchProjects/course-kit.git").
#   - A course submodule that is not checked out is skipped with a note
#     (git submodule update --init courses/<slug>).
#   - A course whose course.yaml has no "schema_version: 2" is a v1 course and is
#     skipped with a note; v2 validation would fail on it for reasons unrelated to the change.
#   - Any validation error fails the hook (exit 1).
#
# Writes nothing outside the repo and creates no temp files.

set -u

if ! command -v course-kit >/dev/null 2>&1; then
  echo "validate-changed-courses: course-kit not found on PATH. Install it (see README)." >&2
  exit 2
fi

slugs=""
for p in "$@"; do
  case "$p" in
    courses/*)
      rest=${p#courses/}
      slug=${rest%%/*}
      [ -n "$slug" ] || continue
      case " $slugs " in
        *" $slug "*) ;;
        *) slugs="$slugs $slug" ;;
      esac
      ;;
  esac
done

if [ -z "$slugs" ]; then
  exit 0
fi

status=0
for slug in $slugs; do
  dir="courses/$slug"
  if [ ! -f "$dir/course.yaml" ]; then
    echo "skip $dir: not checked out (run: git submodule update --init $dir)"
    continue
  fi
  if ! grep -q '^schema_version: *2' "$dir/course.yaml"; then
    echo "skip $dir: v1 course (no schema_version: 2), not validated by course-kit validate"
    continue
  fi
  echo "validate $dir"
  if ! course-kit validate "$dir"; then
    echo "FAILED: $dir" >&2
    status=1
  fi
done

exit $status
