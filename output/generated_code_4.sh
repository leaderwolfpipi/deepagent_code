#!/bin/sh
# .git/hooks/pre-commit

# Run npm audit to check for vulnerabilities
npm audit --audit-level=high
if [ $? -ne 0 ]; then
  echo "❌ High severity vulnerabilities detected in dependencies. Please fix before committing."
  echo "Run 'npm audit fix' to automatically fix issues if possible."
  exit 1
fi

# Alternatively, if using Snyk locally
# snyk test --severity-threshold=high
# if [ $? -ne 0 ]; then
#   echo "❌ High severity vulnerabilities detected by Snyk. Please fix before committing."
#   exit 1
# fi

exit 0