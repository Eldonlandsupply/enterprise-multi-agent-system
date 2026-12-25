# CI/CD Rollback Strategies

To ensure safe deployments, define rollback procedures in your CI/CD pipelines.  A rollback can be triggered manually or automatically when a deployment fails.

## Azure DevOps

Example stage template:

```yaml
# ci/azure-devops/rollback-template.yml
parameters:
  environment: 'production'
  rollback_steps:
    - script: echo "Rolling back deployment"
stages:
  - stage: Rollback
    jobs:
      - job: Rollback
        steps: ${{ parameters.rollback_steps }}
```

## GitHub Actions

Example workflow:

```yaml
# .github/workflows/rollback-example.yml
name: Rollback
"on":
  workflow_dispatch:
    inputs:
      environment:
        description: Environment to roll back
        required: true
        default: production
        type: choice
        options:
          - production
          - staging
permissions:
  contents: read
jobs:
  rollback:
    runs-on: ubuntu-latest
    steps:
      - name: Rollback
        env:
          ROLLBACK_ENVIRONMENT: ${{ inputs.environment }}
        run: |
          case "$ROLLBACK_ENVIRONMENT" in
            production|staging)
              echo "Rolling back ${ROLLBACK_ENVIRONMENT}"
              ;;
            *)
              echo "Unsupported environment"
              exit 1
              ;;
          esac
```

## Best practices

- Test rollback regularly as part of the pipeline.
- Use immutable artifacts so that the rollback action can quickly deploy the previous version.
- Record every rollback event in the audit log with the reason and initiator.
