This section provides information about the Airflow installation using [slightly modified airflow helm chart](/chart/helm/airflow) and [custom qubership platform airflow docker image](/docker/Dockerfile). The helm chart and image changes are described in [readme.md](/README.MD).

- [General Information](#general-information)
  - [Image Changes from Community Version](#image-changes-from-community-version)
  - [Deployment Schema](#deployment-schema)
- [Prerequisites](#prerequisites)
  - [Common](#common)
    - [Restricted Deploy User with Site Manager](#restricted-deploy-user-with-site-manager)
  - [OpenShift](#openshift)
  - [AWS](#aws)
- [Best Practices and Recommendations](#best-practices-and-recommendations)
  - [HWE](#hwe)
    - [Small](#small)  
    - [Medium](#medium)
    - [Large](#large)
- [Parameters](#parameters)
  - [Helm Parameter Configuration Changes from Community Version](#helm-parameter-configuration-changes-from-community-version)
  - [Airflow Site Manager and DR Deployment](#airflow-site-manager-and-dr-deployment)
  - [Custom Preinstall Job](#custom-preinstall-job)
      - [Precreating PostgreSQL Database](#precreating-postgresql-database)
      - [DBaaS Integration](#dbaas-integration)
  - [Declarative DBaaS Integration](#declarative-dbaas-integration)
      - [Declarative DBaaS Parameters](#declarative-dbaas-parameters)
      - [Enabling Declarative DBaaS](#enabling-declarative-dbaas)
      - [Airflow Connections with Declarative DBaaS](#airflow-connections-with-declarative-dbaas)
      - [Using Databases Owned by Another Service](#using-databases-owned-by-another-service)
      - [Switching an Existing Installation to Declarative DBaaS](#switching-an-existing-installation-to-declarative-dbaas)
      - [Troubleshooting Declarative DBaaS](#troubleshooting-declarative-dbaas)
  - [DBaaS Integration for Airflow Connections](#dbaas-integration-for-airflow-connections)
      - [MaaS Integration for Airflow Connections](#maas-integration-for-airflow-connections)
    - [Reading Sensitive Data from Files Instead of Environment Variables](#reading-sensitive-data-from-files-instead-of-environment-variables)
      - [DBaaS Integration Package](#dbaas-integration-package)
      - [Non-DBaaS Configuration](#non-dbaas-configuration)
  - [Creating a Secret for Custom Keycloak Client Registration](#creating-a-secret-for-custom-keycloak-client-registration)
  - [Specifying External Broker](#specifying-external-broker)
  - [Specifying SSL Connections to Redis and Postgres](#specifying-ssl-connections-to-redis-and-postgres)
      - [Redis Connection Configuration](#redis-connection-configuration)
      - [Postgres Connection Configuration](#postgres-connection-configuration)
      - [Getting CA Certificate From Cert-Manager](#getting-ca-certificate-from-cert-manager)
      - [Using SSL with Connections Received from DBaaS](#using-ssl-with-connections-received-from-dbaas)
  - [Airflow Logging Config Classes](#airflow-logging-config-classes)
      - [Default Logging Config Class](#default-logging-config-class)
      - [Enabling Custom Logging Config Class](#enabling-custom-logging-config-class)
      - [Audit Logs](#audit-logs)
  - [Cleaning Airflow Database](#cleaning-airflow-database)
  - [Cleaning Airflow Logs](#cleaning-airflow-logs)
  - [Using Custom Pre-start Command for Pods](#using-custom-pre-start-command-for-pods)
  - [Creating Custom Secrets](#creating-custom-secrets)
  - [Using Git DAG bundle](#using-git-dag-bundle)
      - [Configuring Git connection for Git DAG bundle](#configuring-git-connection-for-git-dag-bundle)
  - [Using S3 DAG Bundle](#using-s3-dag-bundle)
      - [Validating DAG update](#validating-dag-update)
  - [Using Git Sync](#using-git-sync)
      - [Using Community GitSync Approach](#using-community-gitsync-approach)
      - [Using GitSync With Custom Mount Path](#using-gitsync-with-custom-mount-path)
  - [Using Rclone to Sync DAGs From Remote Storage](#using-rclone-to-sync-dags-from-remote-storage)
      - [Using TLS for Rclone Endpoint](#using-tls-for-rclone-endpoint)
      - [Remote Cloud Storage](#remote-cloud-storage)
      - [Using Downloadable ZIP Archive with DAGs](#using-downloadable-zip-archive-with-dags)
  - [Kerberos Support and HostAliases for Workers](#kerberos-support-and-hostaliases-for-workers)
  - [LDAP Support for Web UI](#ldap-support-for-web-ui)
  - [Keycloak User Interface Integration](#keycloak-user-interface-integration)
    - [Airflow FAB provider Integration](#airflow-fab-provider-integration)
    - [Airflow Keycloak Provider integration](#airflow-keycloak-provider-integration)
    - [Custom QS Modified Airflow Keycloak Provider Integration](#custom-qs-modified-airflow-keycloak-provider-integration)
    - [Keycloak With TLS](#keycloak-with-tls)
  - [Enabling HTTPS for Airflow Ingresses](#enabling-https-for-airflow-ingresses)
      - [Using Cert-manager to Get Certificate for Ingress](#using-cert-manager-to-get-certificate-for-ingress)
  - [HTTPRoute for K8S Gateway API Support](#httproute-for-k8s-gateway-api-support)
  - [Enabling HPAs for workers and API server](#enabling-hpas-for-workers-and-api-server)
  - [Prometheus Monitoring and Alerts](#prometheus-monitoring-and-alerts)
      - [Plugin Prometheus Monitoring](#plugin-prometheus-monitoring)
      - [StatsD Prometheus Exporter Monitoring](#statsd-prometheus-exporter-monitoring)
      - [Grafana Dashboard](#grafana-dashboard)
      - [Prometheus Alerts](#prometheus-alerts)
  - [Status Provisioner Job](#status-provisioner-job)
  - [Trino Connection Integration](#trino-connection-integration)
  - [Integration Tests](#integration-tests)
- [Installation](#installation)
  - [On-Prem](#on-prem)
    - [HA Scheme](#ha-scheme)
    - [DR Scheme](#dr-scheme)
    - [Non-HA Scheme](#non-ha-scheme)
  - [AWS](#aws)
  - [Manual Helm Installation](#manual-helm-installation)

# General Information

For more information about Airflow Service, refer to the _Airflow Repository_ at [https://github.com/apache/airflow](https://github.com/apache/airflow).
For more information about Airflow Helm parameters and configuration, refer to the _Official Airflow Helm Documentation_ at [https://airflow.apache.org/docs/helm-chart/stable/index.html](https://airflow.apache.org/docs/helm-chart/stable/index.html).

## Image Changes from Community Version

The base Airflow image in addition to Airflow (airflow:slim-3.4.1-python3.14) contains the following libraries:

* comerr-dev
* unzip
* build-essential
* manpages-dev
* libkrb5-dev
* libsasl2-dev
* libldap2-dev
* libssl-dev
* libnss-wrapper

Also, the image contains the following Python libraries/Airflow extras:

* apache-airflow[celery,kerberos,ldap,statsd,redis,rabbitmq,postgres,cncf.kubernetes]==3.4.1
* celery<5.7
* apache-airflow-providers-git
* apache-airflow-providers-amazon
* apache-airflow-providers-fab
* apache-airflow-providers-keycloak==0.14.0
* airflow-exporter
* Authlib

The image contains Python script for the PG database creation.

PYTHONDONTWRITEBYTECODE is set to 1 in order to prevent writing python bytecode and avoid potential issues with RO filesystem and DAG bundles.

Image Default Entrypoint is modified to avoid the modification of `/etc/passwd` when the username is not set. Instead, [nss_wrapper](https://cwrap.org/nss_wrapper.html) is used. Since celery workers use py-setproctitle that can cause [issues with environment variables](https://github.com/dvarrazzo/py-setproctitle#environment-variables). Therefore, with nss_wrapper, additionally `LNAME` environment variable is exported in Entrypoint to provide the username for python processes. 
**Note**: Alternatively, it is possible to set `SPT_NOENV` environment variable instead of setting `LNAME` to avoid clobbering `/proc/PID/environ`. 

Workaround for [https://github.com/apache/airflow/issues/17546](https://github.com/apache/airflow/issues/17546) is also removed from Entrypoint since MySQL is not supported by Qubership platform.

Also, the image has a package for Qubership DBaaS/MaaS integration.

## Deployment Schema

For more information about the deployment schema, refer to the [Overview](/docs/public/architecture.md).

**Note**: In the Quberhip tested configuration, the Airflow executor is set to Celery executor or Kubernetes executor. By default, the Celery executor is used. To use a Kubernetes executor, set the executor parameter to KubernetesExecutor: `executor: "KubernetesExecutor"`. Also, `rbac.create` parameter must be set to `true` to allow airflow to launch kubernetes executor workers.

**Note**: To upgrade from celeryExecutor to kubernetesExecutor and vice versa, helm uninstallation is needed.

**Note**: According to the Airflow helm chart production guide at [https://airflow.apache.org/docs/helm-chart/stable/production-guide.html#pgbouncer](https://airflow.apache.org/docs/helm-chart/stable/production-guide.html#pgbouncer), it is recommended to use Airflow helm chart with PG Bouncer. However, Qubership used and tested configuration of Airflow does not support the deployment of PG Bouncer with this chart. Instead, to use PG bouncer, you can deploy PG bouncer with Postgres. For more information, refer to the `connectionPooler` section in https://github.com/Netcracker/pgskipper-operator/blob/main/charts/patroni-services/values.yaml.

The main Airflow deployment units are as follows:

* Airflow scheduler deployment deploys the Airflow scheduler pods
* Airflow API Server deployment deploys the Airflow UI
* Airflow DAG Processor deployment deploys DAG processor
* Airflow worker statefulset (deployment in case of stdout logging configuration) deploys Celery workers (only for Celery executor)
* Airflow flower deployment deploys a Web UI built on top of Celery to monitor Celery workers (only for Celery executor, deprecated)
* (optional) Ingress/route that exposes the service outside of the cloud.

# Prerequisites

The prerequisites for the installation are specified in the below sections.

## Common

The common prerequisites are specified below.

* External PostgreSQL server 
* External Redis (or external RabbitMQ)
* Precreated secrets/configmaps with additional configurations, if required

For integration with Qubership Monitoring, ensure that Qubership Monitoring is installed in the cluster and the cluster has monitoring entities defined CRDs for ServiceMonitor, PrometheusRule, and GrafanaDashboard. When deploying with a restricted user, check that the user has permissions for monitoring entities. 

For example:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: prometheus-monitored
rules:
- apiGroups:
  - monitoring.coreos.com
  resources:
  - servicemonitors
  - prometheusrules
  - podmonitors
  verbs:
  - create
  - get
  - list
  - patch
  - update
  - watch
  - delete
- apiGroups:
  - integreatly.org
  resources:
  - grafanadashboards
  verbs:
  - create
  - get
  - list
  - patch
  - update
  - watch
  - delete
```

And 

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
    name: prometheus-monitored
    namespace: airflow-namespace
roleRef:
    apiGroup: rbac.authorization.k8s.io
    kind: Role
    name: prometheus-monitored
subjects:
- kind: User
  name: airflow-deploy-user
```

* If the [Custom Preinstall Job](#custom-preinstall-job) is not used to create a PG database, then create the database in the External PostgreSQL server manually.

**Warning**: When you set the `createUserJob.enabled` parameter, the `airflow users create` command runs at the start of the Airflow pod. Ensure that the PostgreSQL database you are using does not have any conflicting records. For example, another user with the same email ID. It is possible to delete or recreate the user manually after the installation using the Airflow CLI. For more information, refer to [https://airflow.apache.org/docs/stable/cli-ref](https://airflow.apache.org/docs/stable/cli-ref).

### Restricted Deploy User with Site Manager

A restricted deploy user usually does not have permissions to create the cluster role bindings. Hence, it should be created manually as follows:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: {{ .Release.Namespace }}-airflow-sm-auth-role-binding
  labels:
    {{- include "airflow-site-manager.labels" . | nindent 4 }}
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: system:auth-delegator
subjects:
- kind: ServiceAccount
  name: {{ include "airflow-site-manager.serviceAccountName" . }}
  namespace: {{ .Release.Namespace }}
```

In the above example, you should replace the following:

* `{{ .Release.Namespace }}` with the installation namespace 
* `{{- include "airflow-site-manager.labels" . | nindent 4 }}` with the site-manager labels (`airflow-site-manager.labels` installation parameter)
* `{{ include "airflow-site-manager.serviceAccountName" . }}` with the site manager service account name (`airflow-site-manager.serviceAccountName` installation parameter, by default `airflow-site-manager`)

After manually creating the role binding, during the installation, it is necessary to set `airflow-site-manager.siteManager.clusterRoleBinding.install` to "false".

## OpenShift

If you are using the OpenShift cloud with restricted SCC, the Airflow namespace must have specific annotations as follows:

```bash
oc annotate --overwrite namespace airflow openshift.io/sa.scc.uid-range="50000/50000"
oc annotate --overwrite namespace airflow openshift.io/sa.scc.supplemental-groups="50000/50000"
```

**Note**: When using restricted SCC, do not change the minimal number of supplemental-groups annotation. If you have other services installed in the Airflow installation namespace that require different minimal number in supplemental-groups annotation, you can set the `securityContexts.pod.fsGroup` and `statsd.securityContexts.pod.fsGroup` Airflow installation parameters to this minimal number and Airflow should work with different annotation.

**Note**: It is possible to deploy Airflow in the namespace without these annotations. In this case, it is necessary to overwrite the security context in deployment parameters. In the security context, `runAsUser` and `fsGroup` must be set to null. 

For example:

```yaml
securityContexts:
  pod:
    runAsNonRoot: true
    runAsUser: null
    fsGroup: null
    seccompProfile:
      type: RuntimeDefault
  containers:
    capabilities:
      drop:
        - ALL
    allowPrivilegeEscalation: false
    readOnlyRootFilesystem: true
```

## AWS

If required, create the ElasticCache and/or Amazon RDS PG (it is possible to use Aurora PostgreSQL) instances for Airflow. Note that HA is not supported for ElasticCache (it should be possible to specify custom [celery config](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#celery-config-options) for HA ElasticCache, but this is not tested by the platform).

# Best Practices and Recommendations

The recommended configurations that are tested are as follows:

* Celery Executor or Kubernetes executor is used.
* External Postgres/Redis is used.
* No persistence storage for DAGs is used. DAGs are added with the image, using gitSync or rclone.
* Persistence storage for logs is used.
* Triggerer is disabled.

**Note**: When installing Airflow, consider the `fernetKey` parameter. For more information, see [https://airflow.apache.org/docs/apache-airflow/stable/security/secrets/fernet.html](https://airflow.apache.org/docs/apache-airflow/stable/security/secrets/fernet.html). This parameter is used for the database encryption. When not specified in the **values.yaml** file, it is automatically generated as a random value by helm during the installation. In this case, after uninstalling Airflow, the key is lost and it would be impossible to recover the database. Hence, it is recommended to specify this parameter during the installation. It is also recommended to specify the `jwtSecret` parameter during the installation to avoid unnecessary pod restarts during chart upgrades.


## HWE

When configuring resources in Airflow, remember that resource usage in Airflow might depend on the number of DAGs, the complexity of the DAG structure, the DAG schedule and Airflow configuration parameters, for example, `workers.celery.instances`. Also, it is necessary to ensure that the services on which Airflow depends (Postgres/Redis/RabbitMQ) have enough resources.

Aside from container resources and pod replicas, main parameters that also affect the airflow performance are as follows:

|Parameter|Description|Default Value(as per chart, or airflow when not specified in the chart)|
|---|---|---|
|`config.core.parallelism`|This defines the maximum number of task instances that can run concurrently per scheduler in Airflow, regardless of the worker count. Generally, this value multiplied by the number of schedulers in your cluster, is the maximum number of task instances with the running state in the metadata database.|32|
|`config.core.dagbag_import_timeout`|The time before timing out a python file import.|30.0|
|`config.core.dag_file_processor_timeout`|The time before timing out a DagFileProcessor, which processes a dag file.|50|
|`config.scheduler.dag_dir_list_interval`|How often (in seconds) to scan the DAGs directory for new files.|300|
|`config.scheduler.max_dagruns_per_loop_to_schedule`|Number of DagRuns should a scheduler examine (and lock) when scheduling and queuing tasks.|20|
|`config.scheduler.max_dagruns_to_create_per_loop`|Maximum number of DAGs to create DagRuns for per scheduler loop.|10|
|`config.scheduler.max_tis_per_query`|This changes the batch size of queries in the scheduling main loop. This should not be greater than core.parallelism. If this is too high, SQL query performance may be impacted by the complexity of query predicate, and/or excessive locking. Additionally, you may hit the maximum allowable query length for your database. Set this to `0` to use the value of `config.core.parallelism`|16|
|`config.scheduler.parsing_processes`|The scheduler can run multiple processes in parallel to parse dags. This defines the number of processes that will run.|2|
|`config.celery.worker_concurrency`|The concurrency that will be used when starting workers with the airflow celery worker command. This defines the number of task instances that a worker will take, so size up your workers based on the resources on your worker box and the nature of your tasks.|16|
|`config.celery.sync_parallelism`|Number of processes CeleryExecutor uses to sync task state. `0` means to use max (1, number of cores - 1) processes.|0|
|`config.celery.worker_autoscale`|The maximum and minimum number of pool processes that will be used to dynamically resize the pool based on load. Enable autoscaling by providing max_concurrency, min_concurrency with the airflow celery worker command (always keep minimum processes, but grow to maximum if necessary). Pick these numbers based on resources on worker box and the nature of the task. If autoscale option is available, worker_concurrency are ignored. https://docs.celeryq.dev/en/latest/reference/celery.bin.worker.html#cmdoption-celery-worker-autoscale .|None|
|`config.database.sql_alchemy_pool_size`|The SqlAlchemy pool size is the maximum number of database connections in the pool. 0 indicates no limit.|5|
|`config.database.sql_alchemy_pool_recycle`|The SqlAlchemy pool recycle is the number of seconds a connection can be idle in the pool before it is invalidated. This config does not apply to sqlite. If the number of DB connections is ever exceeded, a lower config value will allow the system to recover faster.|1800|
|`config.database.sql_alchemy_max_overflow`|The maximum overflow size of the pool. When the number of checked-out connections reaches the size set in pool_size, additional connections are returned up to this limit. When those additional connections are returned to the pool, they are disconnected and discarded. It follows, then the total number of simultaneous connections the pool allows is pool_size + max_overflow, and the total number of “sleeping” connections the pool allows is `pool_size`. `max_overflow` can be set to -1 to indicate no overflow limit; no limit is placed on the total number of concurrent connections.|10|

Another thing that can affect resources is logging configuration. Too many log messages can affect the scheduler and worker container resources. What's more, when deploying Airflow with logging configuration, that also writes to filesystem, scheduler, and container pods include log groomer sidecars that are responsible for cleaning logs. The resource usage of these sidecars is also affected by logging configuration. Resource usage for the containers can be configured using `workers.celery.logGroomerSidecar.resources` and `scheduler.logGroomerSidecar.resources` parameters.

Qubership platform provides 3 different reference resource profiles, but these profiles should be adjusted per project based on the number of DAGs, structure of DAGs, DAG schedule, and configuration options. 

**Note**: The profiles do not include storage size for logs (`workers.celery.persistence.size` parameter), it should be configured based on your logging configuration, DAG number, DAG structure, and DAG schedule.

### Small

`Small` profile specifies the resources enough to start Airflow with no DAGs and with the following parameters set:

`config.core.parallelism`=8
`config.scheduler.max_tis_per_query`=4
`config.celery.worker_concurrency`=4

The profile resources are shown below:

| Container                             | CPU       | RAM, Mi | Number of containers |
|---------------------------------------|-----------|---------|----------------------|
| Scheduler                             | 0.4       | 768     | 1          |
| Scheduler log groomer sidecar(`*`)    | 0.1       | 256     | 1          |
| API server                            | 0.5       | 1024    | 1          |
| DAG Processor                         | 0.4       | 768     | 1          |
| DAG Processor log groomer sidecar(`*`)| 0.1       | 256     | 1          |
| Worker                                | 0.9       | 1920    | 1          |
| Worker log groomer sidecar(`*`)       | 0.1       | 256     | 1          |
| Migrate database job (`*`)(`**`)      | 0.5       | 512     | 1          |
| Create User Job (`*`)(`**`)           | 0.5       | 512     | 1          |
| Cleanup Database job (`*`)(`**`)       | 0.5       | 512     | 1          |
| Custom Preinstall Job (`*`)(`**`)     | 0.1       | 512     | 1          |
| GitSync(Rclone) sidecar (`*`)         | 0.2       | 512     | 2          |
| StatsD prometheus exporter (`*`)      | 0.1       | 256     | 1          |
| Status Provisioner (`**`)             | 0.2       | 256     | 1          |
| Airflow Site Manager (`*`)            | 0.2       | 256     | 1          |
| Integration Tests (`*`)(`**`)         | 0.2       | 256     | 1          |

Here `*` - optional container based on configuration, `**` - temporary container.

**Note**: The above resources are required for starting, not for working under load. For production, the resources should be increased.

## Medium

`Medium` profile specifies the approximate resources enough to run Airflow for dev purposes or for prod non-HA purposes with a small number of simple DAGs with the following parameters set to default values:

`config.core.parallelism`=32
`config.scheduler.max_tis_per_query`=16
`config.celery.worker_concurrency`=16

The profile resources are shown below:

| Container                             | CPU | RAM, Mi | Number of containers |
|---------------------------------------|-----|---------|----------------------|
| Scheduler                             | 1.0 | 1280    | 1          |
| Scheduler log groomer sidecar(`*`)    | 0.1 | 320     | 1          |
| API server                            | 0.5 | 2048    | 1          |
| DAG Processor                         | 1.0 | 1280    | 1          |
| DAG Processor log groomer sidecar(`*`)| 0.1 | 320     | 1          |
| Worker                                | 1.3 | 3072    | 1          |
| Worker log groomer sidecar(`*`)       | 0.1 | 320     | 1          |
| Migrate database job (`*`)(`**`)      | 1   | 1024    | 1          |
| Create User Job (`*`)(`**`)           | 0.5 | 512     | 1          |
| Cleanup Database job (`*`)(`**`)       | 0.5 | 512     | 1          |
| Custom Preinstall Job (`*`)(`**`)     | 0.1 | 512     | 1          |
| GitSync(Rclone) sidecar (`*`)         | 0.4 | 768     | 2          |
| StatsD prometheus exporter (`*`)      | 0.8 | 1024    | 1          |
| Status Provisioner (`**`)             | 0.2 | 512     | 1          |
| Airflow Site Manager (`*`)            | 0.2 | 512     | 1          |
| Integration Tests (`*`)(`**`)         | 0.2 | 512     | 1          |

Here `*` - optional container based on configuration, `**` - temporary container.

## Large

`Large` profile specifies the approximate resources enough to run Airflow for prod-HA purposes with the following parameters set to default values:

`config.core.parallelism`=24
`config.scheduler.max_tis_per_query`=12
`config.celery.worker_concurrency`=16

The profile resources are shown below:

| Container                            | CPU | RAM, Mi | Number of containers |
|--------------------------------------|-----|---------|----------------------|
| Scheduler                            | 1.2 | 2048    | 2                    |
| Scheduler log groomer sidecar(`*`)   | 0.1 | 320     | 1                    |
| API server                            | 0.8 | 2048    | 1                    |
| DAG Processor                         | 1.0 | 1536    | 2                    |
| DAG Processor log groomer sidecar(`*`)| 0.1 | 320     | 1                    |
| Worker                               | 1.3 | 3072    | 3                    |
| Worker log groomer sidecar(`*`)      | 0.1 | 320     | 1                    |
| Migrate database job (`*`)(`**`)     | 1   | 1024    | 1                    |
| Create User Job (`*`)(`**`)          | 0.5 | 512     | 1                    |
| Cleanup Database job (`*`)(`**`)      | 0.5 | 768     | 1                    |
| Custom Preinstall Job (`*`)(`**`)    | 0.1 | 512     | 1                    |
| GitSync(Rclone) sidecar (`*`)        | 0.4 | 768     | 5                    |
| StatsD prometheus exporter (`*`)     | 0.8 | 1024    | 1                    |
| Status Provisioner (`**`)            | 0.2 | 512     | 1                    |
| Airflow Site Manager (`*`)           | 0.2 | 512     | 1                    |
| Integration Tests (`*`)(`**`)        | 0.2 | 512     | 1                    |

Here `*` - optional container based on configuration, `**` - temporary container.

# Parameters

Airflow platform uses community Airflow chart with some changes. The parameters for community chart can be found at [https://airflow.apache.org/docs/helm-chart/stable/parameters-ref.html](https://airflow.apache.org/docs/helm-chart/stable/parameters-ref.html).

List of modified/added files can be found at [README.md](/README.md). The changes from the community chart version are described below.

## Helm Parameter Configuration Changes from Community Version

The Helm chart works and uses the same parameters as defined in the community version at [https://github.com/apache/airflow/tree/main/chart](https://github.com/apache/airflow/tree/main/chart) and also includes some additional changes as follows:

* Custom preinstall job and its parameters are added. This job can be used to create a database for Airflow and Redis (with or without DBaaS).
* By default, DBaaS integration is enabled. This means that the parameters for DBaaS integration are passed to Airflow and the custom preinstall job.
* `data.metadataSecretName` and `data.brokerUrlSecretName` are set to `metadata-secret` and `broker-url-secret`.
* Airflow configuration environment variables with sensitive information or related to broker/database connections are disabled using the `enableBuiltInSecretEnvVars.*` parameter. The variables include: `AIRFLOW__CORE__FERNET_KEY`, `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`, `AIRFLOW_CONN_AIRFLOW_DB`, `AIRFLOW__API__SECRET_KEY`, `AIRFLOW__API_AUTH__JWT_SECRET`.
* `volumes/volumeMounts` parameters are configured to mount emptyVolume to `/tmp` by default in order to support readOnlyRootFilesystem. Additionaly, secrets that in community version are used as environment variables from above in qubership version are mounted as files through volumes/volumeMounts(and at runtime they are used by Qubership DBaaS integration secrets backend).
* `extraSecrets.*/volumes/volumeMounts`  parameters are used to pass data related to the DBaaS integration.
* The `config.secrets.backend` parameter is set to custom secrets' backend with DBaaS integration (`qsdbaasintegration.dbaas_secrets_backend.DBAASSecretsBackend`).
* The `dbaasDeclarative.*` parameters are added. They allow requesting PostgreSQL and Redis databases with dbaas-operator resources instead of the DBaaS REST API. For more information, refer to [Declarative DBaaS Integration](#declarative-dbaas-integration).
* Parameters for direct Prometheus monitoring support are added. Monitoring is enabled by default, along with StatsD monitoring that comes with the Airflow chart.
* Default StatsD monitoring mappings are edited.
* Using internal Redis/PG is not supported.
* webserver_config.py example is included for integration with Keycloak in API server.
* Additional python logging config Airflow configuration is included. It is used by default and can be disabled by specifying the related parameters during the installation.
* By default, Airflow deploys with celery executor without persistence.
* Triggerer is disabled by default.
* It is possible to specify the number of Flower pods. (**Note**: This change was only made for DR support - specifying more than one flower pod would work incorrectly.)
* DR sitemanager subchart is added.
* Certificate object for integration with cert-manager is added.
* Default security context is set to be in-line with the restricted Pod Security Standards. For more information, refer to the _Pod Security Standards_ documentation at [https://kubernetes.io/docs/concepts/security/pod-security-standards/](https://kubernetes.io/docs/concepts/security/pod-security-standards/). Also, `readOnlyRootFilesystem: true` is set for airflow containers security contexts (except for gitSync/Rclone).
* Added labels required by Qubership release.
* Status provisioner job and parameters for it are added.
* For scheduler, webserver and api-server deployments support of custom Qubership rolling update deployment strategies were added. The `useQubershipDeployerUpdateStrategies` parameter is added that can be used to disable Qubership update strategies (must be set to `false`).
* Automatic HTTPRoute/ingress switch logic is added based on the `GATEWAY_SYSTEM_TYPE`, `GATEWAY_SYSTEM_NAME`, and `GATEWAY_SYSTEM_NAMESPACE` parameters. When `ingress.apiServer.enabled` and `apiServer.httpRoute.enabled` are `null` (the default), the API server Ingress is created if `GATEWAY_SYSTEM_TYPE` contains `legacy-ingress`, and the HTTPRoute is created if it contains `gateway-api-default`. If it contains both values, both resources are created. Set either parameter to `true` or `false` to override this logic. Setting both to `true` fails the deployment. By default, `parentRefs` of the HTTPRoute and the redirect HTTPRoute point to the Gateway defined by `GATEWAY_SYSTEM_NAME` and `GATEWAY_SYSTEM_NAMESPACE`. For more information, refer to [HTTPRoute for K8S Gateway API Support](#httproute-for-k8s-gateway-api-support).
* Since HTTP Route for api server is present, `gateway-api-converter.netcracker.com/ignore: "true"` annotation is added by default to airflow API server ingress to indicate that it does not need to be converted to HTTPRoute.
* `values.schema.json` is changed. `values.schema.json` is not stored in this repository, but during the transfer-image build airflow schema is downloaded from airflow repository and modified. All upstream parameters are kept. The default values of the parameters that are set in the Qubership `values.yaml` are changed to the Qubership values, and Qubership-specific parameters are added. Most upstream sections do not allow unknown parameters, so a misspelled, moved, or removed parameter in these sections fails the installation or upgrade with a schema validation error.
* `airflowPodSecurityContext` template logic is modified in order to remove `runAsUser` and `fsGroup` from default security if .Values.PAAS_PLATFORM parameter is set to "OPENSHIFT".

**Note**: `volumes` parameter by default assumes that Airflow service name is set to `airflow`. If the service name is changed using, for example, `fullnameOverride` parameter, `secretName` fields of secrets in `volumes` parameter must be adjusted accordingly. 

### Using Non-DBaaS Airflow Installation

By default with Qubership changes, Airflow deployment uses DBaaS integration. To install without DBaaS, some changes must be made in the installation parameters:

* Since `data.metadataSecretName` and `data.brokerUrlSecretName` are not set to `~` by default, if you want to use other data parameters, you must manually set `data.metadataSecretName` and `data.brokerUrlSecretName` to `~`.
* `enableBuiltInSecretEnvVars.AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`, `enableBuiltInSecretEnvVars.AIRFLOW_CONN_AIRFLOW_DB`, and `enableBuiltInSecretEnvVars.AIRFLOW__CELERY__BROKER_URL`, `enableBuiltInSecretEnvVars.AIRFLOW__CORE__FERNET_KEY`, `enableBuiltInSecretEnvVars.AIRFLOW__API__SECRET_KEY`, `enableBuiltInSecretEnvVars.AIRFLOW__API_AUTH__JWT_SECRET` parameters must be set to `true`.
* `volumes`/`volumeMounts` parameters must be set to `[]` or to the empty volume mountet to `/tmp` (if read only filesystem support is required).
* The `env` parameter must be set to `[]` or to the required value in the installation environments.
* `extraSecrets` must contain `{'dbaas-connection-params-main': ~}` to avoid unnecessary DBaaS secret creation.
* `config.secrets.backend` must be set to `~`.
* `customPreinstallJob` must be reconfigured based on the installation requirements.

## Airflow Site Manager and DR Deployment

Airflow supports deployment in the active-standby DR scheme. [Airflow Site Manager](/docs/public/airflow-site-manager.md) is used for the DR deployment. 

* On an active site,  
  * Airflow components such as API Server, Scheduler, Workers, Flower are scaled up and should be deployed with replicas>0. The Flower component can be skipped.  
    Replicas' count should be the same as specified in the Airflow Site Manager's deployment parameters, namely, `FLOWER_REPLICAS`, `SCHEDULER_REPLICAS`, `API_SERVER_REPLICAS`, `DAG_PROCESSOR_REPLICAS` and `WORKER_REPLICAS`.
  * `airflow-site-manager.dr.mode` should be set to `active`.  
 
* On a standby site,   
  * Airflow components such as API Server, Scheduler, Workers, Flower are scaled down and should be deployed with replicas=0.
  * The PostgreSQL database creation job should be switched off:

```yaml
customPreinstallJob:
    enabled: false # <----- switching off DB creation
    ...
    command: ~
    args: ["python", "/bin/createdb.py"]
    extraSecrets:
      'postgres-conn':
        stringData: |
          POSTGRES_HOST: {{ .Values.data.metadataConnection.host }}
          POSTGRES_PORT: "{{ .Values.data.metadataConnection.port }}"
          DB_NAME: {{ .Values.data.metadataConnection.db }}
          DB_USER: {{ .Values.data.metadataConnection.user }}
          POSTGRES_PASSWORD: {{ .Values.data.metadataConnection.pass }}
          POSTGRES_ADMIN_USER: usrname
          POSTGRES_ADMIN_PASSWORD: passwd
    extraEnvFrom: |
      - secretRef:
          name: 'postgres-conn'
```

  * DB migration should be switched off:

```yaml
    migrateDatabaseJob:
     enabled: false
 ```

  * `airflow-site-manager.dr.mode` should be set to `standby`.
* The database (PostgreSQL) and broker (Redis) settings, which are in the `data` section of the deployment parameters should be the same, except for `data.createPostgresDB`.

You can enable the Airflow Site Manager deployment by the Airflow `airflow-site-manager.enabled` deployment parameter. As the Airflow's chart is a parent chart, it can override the Airflow Site Manager deployment parameters.
All the possible parameters are listed below.

| Parameter                                                    | Mandatory                        | Type            | Default                                                                                | Description                                                                                                                                                                                                                 |
|--------------------------------------------------------------|----------------------------------|-----------------|----------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `airflow-site-manager.enabled`                               | false                            | bool            | `false`                                                                                | Enables the Airflow Site Manager deployment.                                                                                                                                                                                |
| `airflow-site-manager.image.repository`                      | false                            | string          | ghcr.io/netcracker/qubership-airflow-site-manager                                      | Docker images repository.                                                                                                                                                                                                   |
| `airflow-site-manager.image.pullPolicy`                      | false                            | string          | `"IfNotPresent"`                                                                       | The image pull policy.                                                                                                                                                                                                      |
| `airflow-site-manager.image.tag`                             | false                            | string          | `main`                                                                                 | This overrides the image tag.                                                                                                                                                                                               |
| `airflow-site-manager.imagePullSecrets`                      | false                            | list            | `[]`                                                                                   | The image pull secrets.                                                                                                                                                                                                     |
| `airflow-site-manager.siteManager.cr.install`                | false                            | bool            | `false`                                                                                | Deploy the site-manager CR.                                                                                                                                                                                                 |
| `airflow-site-manager.siteManager.clusterRoleBinding.install`| false                            | bool            | `true`                                                                                 | Deploy the site-manager Cluster Role Binding.                                                                                                                                                                                                 |
| `airflow-site-manager.siteManager.startAfter`                | true                             | list            | `[]`                                                                                   | The list of DR services Airflow depends on. Currently, it is PostgreSQL. The name of the service should be as in its site-manager CR. The Site Manager client renders services' names in the table of statuses.             |
| `airflow-site-manager.siteManager.timeout`                   | false                            | int             | `180`                                                                                  | The timeout site-manager waits for Airflow SM to respond.                                                                                                                                                                   |
| `airflow-site-manager.siteManager.tls.enabled`               | false                            | bool            | `false`                                                                                | Enable tls for SM.                                                                                                                                                                                                          |
| `airflow-site-manager.FLOWER_REPLICAS`                       | false                            | int             | `1`                                                                                    | The required number of `flower` replicas in the active mode. It must be 0 or 1.                                                                                                                                             |
| `airflow-site-manager.SCHEDULER_REPLICAS`                    | false                            | int             | `1`                                                                                    | The required number of `scheduler` replicas in the active mode.                                                                                                                                                             |
| `airflow-site-manager.API_SERVER_REPLICAS`                   | false                            | int             | `1`                                                                                    | The required number of `api server` replicas in the active mode.                                                                                                                                                            |
| `airflow-site-manager.DAG_PROCESSOR_REPLICAS`                | false                            | int             | `1`                                                                                    | The required number of `DAG processor` replicas in the active mode.                                                                                                                                                         |
| `airflow-site-manager.WORKER_REPLICAS`                       | false                            | int             | `1`                                                                                    | The required number of CeleryExecutor `worker` replicas in the active mode.                                                                                                                                                 |
| `airflow-site-manager.START_TIMEOUT`                         | false                            | int             | `120`                                                                                  | The timeout to wait for the Airflow Operator to start after it has been switched to the active mode.                                                                                                                        |
| `airflow-site-manager.SHUTDOWN_TIMEOUT`                      | false                            | int             | `25`                                                                                   | The timeout to wait for the Airflow Operator to scale to 0 after it has been switched to the standby mode.                                                                                                                  |
| `airflow-site-manager.RESOURCE_FOR_DR`                       | true                             | string          | '"" v1 configmaps airflow-dr-state'                                                    | A DRD parameter. The value must not be changed. It specifies configmap, which is used to store and manage the Airflow DR state. The configmap contains the DR mode and a state of the mode change.                          |                                                                                                                                                                      
| `airflow-site-manager.USE_DEFAULT_PATHS`                     | true                             | string          | `false`                                                                                | A DRD parameter. The value must not be changed. Airflow's DRD resource is a configmap and has its own parameters.                                                                                                           |
| `airflow-site-manager.DISASTER_RECOVERY_MODE_PATH`           | true                             | string          | `data.mode`                                                                            | A DRD parameter. The value must not be changed. It is the DRD configmap's parameter to store the Airflow DR mode.                                                                                                           |
| `airflow-site-manager.DISASTER_RECOVERY_NOWAIT_PATH`         | true                             | string          | `data.noWait`                                                                          | A DRD parameter. The value must not be changed. This parameter specifies the path to the disaster recovery no-wait field in the Airflow DR configmap.                                                                       |
| `airflow-site-manager.DISASTER_RECOVERY_STATUS_MODE_PATH`    | true                             | string          | `data.status_mode`                                                                     | A DRD parameter. The value must not be changed. This parameter specifies the path to the disaster recovery status `mode` field in the Airflow DR configmap.                                                                 |
| `airflow-site-manager.DISASTER_RECOVERY_STATUS_STATUS_PATH`  | true                             | string          | `data.status_status`                                                                   | A DRD parameter. The value must not be changed. This parameter specifies the path to the disaster recovery status `status` field in the Airflow DR configmap.                                                               |
| `airflow-site-manager.DISASTER_RECOVERY_STATUS_COMMENT_PATH` | true                             | string          | `data.status_comment`                                                                  | A DRD parameter. The value must not be changed. This parameter specifies the path to the disaster recovery status `comment` field in the Airflow DR configmap. The comment contains information about the last mode change. |                                                                                                                                                                                                                |
| `airflow-site-manager.DISASTER_RECOVERY_NOWAIT_AS_STRING`    | true                             | string          | `true`                                                                                 | A DRD parameter. The value must not be changed. If this parameter is true, the DRD uses string values for the no-wait parameter, otherwise a Boolean value is used.                                                         |
| `airflow-site-manager.TREAT_STATUS_AS_FIELD`                 | true                             | string          | `true`                                                                                 | A DRD parameter. The value must not be changed. It specifies that a configmap is used as a DRD resource instead of a CR.                                                                                                    |
| `airflow-site-manager.HEALTH_MAIN_SERVICES_ACTIVE`           | true                             | string          | `deployment airflow-api-server`                                                        | A DRD parameter. It must not be empty. This parameter is not used in the Airflow DR, but is required to be set by DRD.                                                                                                      |
| `airflow-site-manager.HTTP_AUTH_ENABLED`     | false                            | boolean          | `false`                                                                          | A DRD parameter. It specifies if the authentication should be enabled.                                        |
| `airflow-site-manager.SM_SECURE_AUTH`     | false                            | boolean          | `false`                                                                          | A DRD parameter. It specifies whether the smSecureAuth mode is enabled for Site Manager.                                   |
| `airflow-site-manager.SITE_MANAGER_SERVICE_ACCOUNT_NAME`     | false                            | string          | `sm-auth-sa`                                                                           | A DRD parameter. It specifies the name of the service account used by site-manager. It should be set along with `SITE_MANAGER_NAMESPACE` to enable JWT token checks for DR requests.                                        |
| `airflow-site-manager.SITE_MANAGER_NAMESPACE`                | false                            | string          | `site-manager`                                                                         | A DRD parameter. It specifies the namespace where Site-Manager of K8s' clusters are deployed. It should be set along with `SITE_MANAGER_SERVICE_ACCOUNT_NAME` to enable JWT token checks for DR requests.                   |
| `airflow-site-manager.SITE_MANAGER_CUSTOM_AUDIENCE`          | false                            | string          | `sm-services`                                                                         | A DRD parameter. It specifies the name of custom audience for the rest api token, that is used to connect with services. It is necessary if Site Manager installed with `SM_SECURE_AUTH=true`, and has applied custom audience (`sm-services` by default). It is considered if `airflow-site-manager.SM_SECURE_AUTH` parameter is set to `true`.                   |
| `airflow-site-manager.dr.mode`                               | true                             | string          | `standby`                                                                              | The DR mode of Airflow. It should be `active` or `standby`.                                                                                                                                                                 |
| `airflow-site-manager.dr.noWait`                             | false                            | bool            | `false`                                                                                | It specifies whether it is a failover or not.                                                                                                                                                                               |
| `airflow-site-manager.securityContexts.pod`                  | false                            | object          | `{}`                                                                                   | The Airflow Site Manager pod security context.                                                                                                                                                                              |
| `airflow-site-manager.securityContexts.container`            | false                            | object          | `{}`                                                                                   | The Airflow Site Manager container security context.                                                                                                                                                                        |
| `airflow-site-manager.service.type`                          | false                            | string          | `ClusterIP`                                                                            | The type of the Kubernetes service.                                                                                                                                                                                         |
| `airflow-site-manager.service.port`                          | false                            | int             | `8080`                                                                                 | Do not change it. The Site Manager uses the 8080 port.                                                                                                                                                                      |
| `airflow-site-manager.ingress`                               | false                            | object          | `{}`                                                                                   | Set the proper `host` if ingress is enabled.                                                                                                                                                                                |
| `airflow-site-manager.ingress.enabled`                       | false                            | bool            | false                                                                                  | Enables the Airflow Site Manager ingress creation.                                                                                                                                                                          |
| `airflow-site-manager.ingress.hosts`                         | Mandatory if ingress is enabled.  | list ob objects | -                                                                                      | The Ingress host. It should be compatible with the cluster's ingress URL routing rules.                                                                                                                                     |
| `airflow-site-manager.ingress.path`                          | Mandatory if ingress is enabled. | string          | -                                                                                      | It should be set to '/'.                                                                                                                                                                                                    |
| `airflow-site-manager.logLevel`                              | false                            | int             | `2`                                                                                    | Set higher levels up to 4 for more verbose logging.                                                                                                                                                                         |
| `airflow-site-manager.resources`                             | false                            | object          | `{}`                                                                                   | The pod resource requests and limits.                                                                                                                                                                                       |
| `airflow-site-manager.labels`                                | false                            | object          | `app.kubernetes.io/part-of: 'airflow'`                                                 | Labels to add to Site Manager objects.                                                                                                                                                                                      |
| `airflow-site-manager.priorityClassName`                     | false                            | string          | `~`                                                                                    | Priority class name for airflow site manager.                                                                                                                                                                               |

Following is an example of Airflow Site Manager deployment parameters:

```yaml
airflow-site-manager:
  enabled: true
  siteManager:
    cr:
      install: true
    startAfter: ["postgres"]
    timeout: 180
  HTTP_AUTH_ENABLED: true
  SM_SECURE_AUTH: false
  SITE_MANAGER_SERVICE_ACCOUNT_NAME: sm-auth-sa
  SITE_MANAGER_NAMESPACE: site-manager
  START_TIMEOUT: 120
  SHUTDOWN_TIMEOUT: 25
  FLOWER_REPLICAS: 1
  DAG_PROCESSOR_REPLICAS: 1
  SCHEDULER_REPLICAS: 1
  API_SERVER_REPLICAS: 1
  WORKER_REPLICAS: 2
  logLevel: 2
  ingress:
    enabled: true
    annotations: {}
    hosts:
      - host: "airflow-site-manager.your.cluster.qubership.com"
        paths:
          - path: /
            backend:
              servicePort: 8080
```

**Note**: There is another option for PG replication that can be used with Hadoop deployments. For more information, see [Airflow HDFS DR Sync DAG](/docs/public/dr-sync-dag.md).

## Custom Preinstall Job

**Note**: To disable the job, set `customPreinstallJob.enabled` to false.
**Note**: To disable the job only for update, set `customPreinstallJob.runOnUpdate` to false.

In addition to official Airflow helm chart, this helm chart provides a custom preinstall job that is based on helm pre-install hook and can execute custom command before the Airflow installation. For more information, refer to [https://helm.sh/docs/topics/charts_hooks/](https://helm.sh/docs/topics/charts_hooks/). 
It is possible to add custom permissions using a Kubernetes role for this job if needed (for example, if the job is used to create Kubernetes objects). The job supports the following parameters:

|Name|Description|
|---|---|
|customPreinstallJob.enabled|Specifies if the custom predeploy job is deployed.|
|customPreinstallJob.labels|Specifies the podLabels for the job. They are added to global labels and to labels required by the cloud release.|
|customPreinstallJob.resources|Specifies the resources for the job.|
|customPreinstallJob.extraSecrets|Specifies the extra secrets that can be deployed with the job.|
|customPreinstallJob.extraConfigMaps|Specifies the extra configuration maps that can be deployed with the job.|
|customPreinstallJob.extraVolumes|Specifies the extra volumes for the job container.|
|customPreinstallJob.extraVolumeMounts|Specifies the extra volume mounts for the job container.|
|customPreinstallJob.env|Specifies the environment for the job container.|
|customPreinstallJob.extraEnvFrom|Specifies the extraEnvFrom for the job container.|
|customPreinstallJob.serviceAccount.create|Specifies if the service account for the job should be created.|
|customPreinstallJob.serviceAccount.name|Specifies preinstall job service account name (can be templated).|
|customPreinstallJob.role.create|Specifies if the role for the job should be created.|
|customPreinstallJob.role.rules|Specifies the rules for the job role.|
|customPreinstallJob.command|Specifies the command for the job.|
|customPreinstallJob.args|Specifies the arguments for the job.|
|customPreinstallJob.useHelmHooks|Specifies if helm hooks will annotations will be applied by default.|
|customPreinstallJob.runOnUpdate|Specifies if the preinstall job will also run pre-update.|
|customPreinstallJob.jobAnnotations|Specifies additional annotations for the job.|

By default, the parameters for [DBaaS to Create Postgres and Redis Databases](#dbaas-integration) are set with Qubership release requirements. These parameters need modification based on your cloud setup:

```yaml
customPreinstallJob:
  enabled: true
  labels: {}
  resources: {}
  useHelmHooks: true
  runOnUpdate: false
  jobAnnotations: {}
  priorityClassName: ~
  serviceAccount:
    create: true
    name: airflow
  role:
    create: true
    rules:
      - apiGroups:
          - ""
        resources:
          - secrets
        verbs:
          - create
          - get
          - delete
          - update
  securityContexts:
    pod: {}
    container: {}
  command:
    - python
  args:
    - /bin/create_dbs_dbaas.py
  extraSecrets:
    'dbaas-connection-params-preins':
      stringData: |
        DBAAS_HOST: 'insert.api.dbaas.addres.here.svc'
        DBAAS_USER: 'insert dbaas user here'
        DBAAS_PASSWORD: 'insert dbaas password here'
        DBAAS_PG_DB_OWNER: 'insert dbaas pg owner here'
        DBAAS_PG_BACKUP_DISABLED: 'true'
        DBAAS_PG_MICROSERVICE_NAME: 'insert pg microservice name here'
        DBAAS_REDIS_DB_OWNER: 'insert dbaas redis password here'
        DBAAS_REDIS_BACKUP_DISABLED: 'true'
        DBAAS_REDIS_MICROSERVICE_NAME: 'insert redis microservice name here'
        AIRFLOW_EXECUTOR: '{{ .Values.executor }}'
        DBAAS_M2M_ENABLED: 'false'
  extraEnvFrom: ~
  extraVolumes:
    - name: dbaas-connection-params-preins
      secret:
        secretName: dbaas-connection-params-preins
        defaultMode: 0400
    - name: dbaas-m2m-token
      projected:
        sources:
          - serviceAccountToken:
              audience: dbaas
              expirationSeconds: 3600
              path: token
        defaultMode: 420
  extraVolumeMounts:
    - name: dbaas-connection-params-preins
      mountPath: /var/run/secrets/airflow
      readOnly: true
    - name: dbaas-m2m-token
      readOnly: true
      mountPath: /var/run/secrets/tokens/dbaas
```

The possible use cases that are implemented on the Qubership side are described below.

### Precreating PostgreSQL Database

You can use the custom preinstall job to create Postgres database during the Airflow installation. Platform provides a [python script](/docker/createdb.py) that creates a database and user in the PG database using administrator credentials. For this script to work, it is required to use the following parameters:

```yaml
customPreinstallJob:
  enabled: true
  resources: {}
  env: []
  serviceAccount:
    create: false
  role:
    create: false
  command: ~
  args: ["python", "/bin/createdb.py"]
  extraSecrets:
    'postgres-conn':
      stringData: |
        POSTGRES_HOST: {{ .Values.data.metadataConnection.host }}
        POSTGRES_PORT: "{{ .Values.data.metadataConnection.port }}"
        DB_NAME: {{ .Values.data.metadataConnection.db }}
        DB_USER: {{ .Values.data.metadataConnection.user }}
        POSTGRES_PASSWORD: {{ .Values.data.metadataConnection.pass }}
        POSTGRES_ADMIN_USER: usrname
        POSTGRES_ADMIN_PASSWORD: passwd
  extraEnvFrom: |
    - secretRef:
        name: 'postgres-conn'
```

### DBaaS Integration

You can use the custom preinstall job to create Postgres and Redis databases using DBaaS during the Airflow installation. Platform provides a reference [python script](/docker/create_dbs_dbaas.py) that creates the databases using DBaaS. For this script to work, use the following parameters (set by default):

```yaml
...
customPreinstallJob:
  enabled: true
  labels: {}
  resources: {}
  serviceAccount:
    create: true
    name: airflow
  role:
    create: true
    rules:
      - apiGroups:
          - ""
        resources:
          - secrets
        verbs:
          - create
          - get
          - delete
          - update
  securityContexts:
    pod: {}
    container: {}
  command: ~
  args: ["python", "/bin/create_dbs_dbaas.py"]
  extraSecrets:
    'dbaas-connection-params-preins':
      stringData: |
        DBAAS_HOST: 'insert.api.dbaas.addres.here.svc'
        DBAAS_USER: 'insert dbaas user here'
        DBAAS_PASSWORD: 'insert dbaas password here'
        DBAAS_PG_DB_OWNER: 'insert dbaas pg owner here'
        DBAAS_PG_BACKUP_DISABLED: 'true'
        DBAAS_PG_MICROSERVICE_NAME: 'insert pg microservice name here'
        DBAAS_REDIS_DB_OWNER: 'insert dbaas redis password here'
        DBAAS_REDIS_BACKUP_DISABLED: 'true'
        DBAAS_REDIS_MICROSERVICE_NAME: 'insert redis microservice name here'
        AIRFLOW_EXECUTOR: '{{ .Values.executor }}'
        DBAAS_M2M_ENABLED: 'false'
  extraVolumes:
    - name: dbaas-connection-params-preins
      secret:
        secretName: dbaas-connection-params-preins
        defaultMode: 0400
    - name: dbaas-m2m-token
      projected:
        sources:
          - serviceAccountToken:
              audience: dbaas
              expirationSeconds: 3600
              path: token
        defaultMode: 420
  extraVolumeMounts:
    - name: dbaas-connection-params-preins
      mountPath: /var/run/secrets/airflow
      readOnly: true
    - name: dbaas-m2m-token
      readOnly: true
      mountPath: /var/run/secrets/tokens/dbaas
```

In the above example, please note the `DBAAS_M2M_ENABLED` parameter. When it is set to `true`, the script will grant DBaaS permissions to all airflow service accounts for created PG/redis databases. `HELM_RELEASE_NAME` environment variable (or `dbaas-connection-params-preins` secret parameter) can be used to define service account names. By default it's `airflow`, so service account name example would be `airflow-dag-processor`. Authentication used will depend on whether `DBAAS_USER`/`DBAAS_PASSWORD` parameters are specified. If they are, login to DBaaS in the script will be done using these credentials, if not, authentication will be done using k8s token (that is mounted using `customPreinstallJob.extraVolumes`/`customPreinstallJob.extraVolumeMounts`). If `DBAAS_M2M_ENABLED` parameter is set to `false` (default), permissions to airflow service accounts will not be granted in DBaaS.
Note that `DBAAS_M2M_ENABLED` and `customPreinstallJob.runOnUpdate` can be used to run the preinstall job during an Airflow update in order to grant database permissions to service accounts when migrating from password authentication in DBaaS to m2m.

Platform also provides a DBaaS integration package for Airflow that [implements](/docker/dbaasintegrationpackage/qsdbaasintegration/dbaas_secrets_backend.py) Airflow custom secrets' backend. For more information, refer to [https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/secrets-backend/index.html](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/secrets-backend/index.html). It is intended to be used with the custom preinstall job DBaaS script. The custom secrets' backend gets Redis and PG connections for Airflow from DBaaS. To enable custom secrets' backend, the following parameters must be specified (set by default):

```yaml
...
env:
  - name: AIRFLOW__DATABASE__SQL_ALCHEMY_CONN_SECRET
    value: airfow_pg_main_conn
  - name: AIRFLOW__CORE__SQL_ALCHEMY_CONN_SECRET
    value: airfow_pg_main_conn
  - name: AIRFLOW__CELERY__BROKER_URL_SECRET
    value: airfow_celery_redis_main_conn
...
enableBuiltInSecretEnvVars:
  AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: false
  AIRFLOW_CONN_AIRFLOW_DB: false
  AIRFLOW__CELERY__BROKER_URL: false
...
extraSecrets:
  'dbaas-connection-params-main':
    stringData: |
      DBAAS_HOST: 'insert.api.dbaas.addres.here.svc'
      DBAAS_USER: 'insert dbaas user here'
      DBAAS_PASSWORD: 'insert dbaas password here'
      DBAAS_PG_DB_OWNER: 'insert dbaas pg owner here'
      DBAAS_PG_BACKUP_DISABLED: 'true'
      DBAAS_PG_MICROSERVICE_NAME: 'insert pg microservice name here'
      DBAAS_REDIS_DB_OWNER: 'insert dbaas redis password here'
      DBAAS_REDIS_BACKUP_DISABLED: 'true'
      DBAAS_REDIS_MICROSERVICE_NAME: 'insert redis microservice name here'
      AIRFLOW_EXECUTOR: '{{ .Values.executor }}'
      MAAS_HOST: 'insert.api.maas.addres.here.svc'
      DBAAS_M2M_ENABLED: 'false'
      MAAS_M2M_ENABLED: 'true'
#      MAAS_USER: 'insert maas user here when not using m2m'
#      MAAS_PASSWORD: 'insert maas password here when not using m2m'
...
volumes:
...
  - name: dbaas-connection-params-main
    secret:
      secretName: dbaas-connection-params-main
      defaultMode: 0400
  - name: dbaas-m2m-token
    projected:
      sources:
        - serviceAccountToken:
            audience: dbaas
            expirationSeconds: 3600
            path: token
      defaultMode: 420
  - name: maas-m2m-token
    projected:
      sources:
        - serviceAccountToken:
            audience: maas
            expirationSeconds: 3600
            path: token
      defaultMode: 420
...
volumeMounts:
...
  - name: dbaas-connection-params-main
    mountPath: /var/run/secrets/airflow
    readOnly: true
  - name: dbaas-m2m-token
    readOnly: true
    mountPath: /var/run/secrets/tokens/dbaas
  - name: maas-m2m-token
    readOnly: true
    mountPath: /var/run/secrets/tokens/maas
...
config:
...
  secrets:
    backend: qsdbaasintegration.dbaas_secrets_backend.DBAASSecretsBackend
...

```

In the above example, MAAS parameters are not needed, if MAAS integration is not used.

For DBaaS, by default, password authentication is used (`DBAAS_M2M_ENABLED: 'false'`), and `DBAAS_USER`/`DBAAS_PASSWORD` must be specified in the stringData of `dbaas-connection-params-main` secret. To switch to m2m authentication using k8s service accounts, set `DBAAS_M2M_ENABLED` to `true` and remove `DBAAS_USER`/`DBAAS_PASSWORD` from the secret. The `dbaas-m2m-token` volume/volumeMount is included by default and is used automatically when m2m is enabled.

For MaaS, by default, m2m authentication using k8s service accounts is used. However, if needed, it is possible to use password authentication. For this, `MAAS_M2M_ENABLED` parameter must be set to `false`, and `MAAS_USER`/`MAAS_PASSWORD` parameters must be specified in stringData of `dbaas-connection-params-main` secret. Also, no need to pass `maas-m2m-token` volume/volumeMount in this case.

**Note**: By default, the `DBAAS_PG_DB_NAME_PREFIX` parameter is not set. This means that the database name is provided by the DBaaS aggregator. The `DBAAS_PG_DB_NAME_PREFIX` parameter can be used to set the prefix for the PG database name.

**Note**: For SSL configuration, see [Specifying SSL Connections to Redis and Postgres](#specifying-ssl-connections-to-redis-and-postgres).

**Note**: When DBAAS/MAAS has TLS enabled on API, it is possible to use `DBAAS_API_VERIFY` parameter for preinstall job and Airflow containers to configure TLS verification. By default, it is enabled, but it is possible to set it to `False` in order to disable cert verification. It is also possible to set it to custom path in order to use custom certificate for verification. Alternatively, it is possible to use `REQUESTS_CA_BUNDLE` and `SSL_CERT_FILE` environment variables, but it will affect all python requests.

## Declarative DBaaS Integration

By default, the custom preinstall job and the secrets backend request databases from the DBaaS REST API. With `dbaasDeclarative.enabled: true`, the chart renders `InternalDatabase` and `DatabaseSecretClaim` resources for the [dbaas-operator](https://github.com/Netcracker/qubership-dbaas/blob/main/dbaas-operator/docs/DBaaS%20Operator.md) instead. The operator provisions the databases in DBaaS and writes their connection properties into Kubernetes Secrets. Airflow pods mount these Secrets, and the secrets backend reads the properties from the mounted files. In this mode, Airflow does not call the DBaaS REST API for PostgreSQL and Redis. MaaS (Kafka) connections still use the REST API. The parameter is `false` by default, so existing installations are not affected.

Prerequisites:

* The dbaas-operator and its CRDs are installed in the cluster.
* The dbaas-operator has no cluster-wide permissions for Secrets. With `dbaasDeclarative.rbac.create: true` (default), the chart creates a Role and RoleBinding that let the operator service account write Secrets in the Airflow namespace. Disable it if the namespace already grants this access.
* The `dbaas-connection-params-main` secret is still mounted into the pods, so it must exist. The default `extraSecrets` creates it. The secrets backend does not read `DBAAS_HOST` or the other DBaaS REST parameters for PostgreSQL and Redis in this mode. Keep `MAAS_HOST` and the other MaaS parameters in it if you use MaaS connections. If you do not use MaaS, you can disable the secret: set `extraSecrets` to `{'dbaas-connection-params-main': ~}` and override `volumes` and `volumeMounts` without the `dbaas-connection-params-main` entries. Because these parameters replace the defaults, copy all other entries from `values.yaml`, including `dbaas-declarative-postgresql` and `dbaas-declarative-redis`.

### Declarative DBaaS Parameters

| Parameter                                      | Default                       | Description                                                                                                                                                                       |
|------------------------------------------------|-------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `dbaasDeclarative.enabled`                     | `false`                       | Render the dbaas-operator resources and read PostgreSQL and Redis connection properties from the Secrets they create.                                                             |
| `dbaasDeclarative.operatorNamespace`           | `dbaas-operator`              | Namespace of the dbaas-operator instance that manages the resources. Helm templating is supported, for example `{{ .Values.SOME_NAMESPACE }}`.                                    |
| `dbaasDeclarative.rbac.create`                 | `true`                        | Create the Role and RoleBinding that let the operator write Secrets in the Airflow namespace.                                                                                     |
| `dbaasDeclarative.rbac.operatorServiceAccount` | `dbaas-operator`              | Service account of the operator, in `operatorNamespace`.                                                                                                                          |
| `dbaasDeclarative.postgresql.microserviceName` | `airflow`                     | `microserviceName` in the classifier of the Airflow metadata database.                                                                                                            |
| `dbaasDeclarative.postgresql.namespace`        | release namespace             | Namespace in the classifier. Set it only for a database owned by another namespace (see [Using Databases Owned by Another Service](#using-databases-owned-by-another-service)). |
| `dbaasDeclarative.postgresql.namePrefix`       | `""`                          | Prefix of the physical database name, same as `DBAAS_PG_DB_NAME_PREFIX` in the REST mode.                                                                                         |
| `dbaasDeclarative.postgresql.secretName`       | `<fullname>-dbaas-postgresql` | Name of the Secret that the operator writes. Change it only together with the `dbaas-declarative-postgresql` volume.                                                              |
| `dbaasDeclarative.redis.*`                     | as for `postgresql`           | The same parameters for the Celery broker database. The Redis resources are created only when using `CeleryExecutor`. The default Secret name is `<fullname>-dbaas-redis`.              |
| `dbaasDeclarative.existingConnections`         | `[]`                          | Connections whose database is owned by another service. See [Using Databases Owned by Another Service](#using-databases-owned-by-another-service).                                |
| `dbaasDeclarative.serviceName`                 | `airflow`                     | Service name that Airflow uses to claim the databases listed in `existingConnections`.                                                                                            |

### Enabling Declarative DBaaS

```yaml
dbaasDeclarative:
  enabled: true
  operatorNamespace: dbaas-operator
```

The chart creates these resources in the Airflow namespace, where `<fullname>` is the Airflow fullname (`airflow` by default):

* `InternalDatabase` and `DatabaseSecretClaim` named `<fullname>-postgresql` for the metadata database, with the Secret `<fullname>-dbaas-postgresql`.
* The same pair named `<fullname>-redis` for the Celery broker, with the Secret `<fullname>-dbaas-redis`. They are created only when `executor` contains `CeleryExecutor`.

The default `volumes` and `volumeMounts` mount the Secrets into all Airflow containers at `/var/run/secrets/dbaas-declarative/postgresql` and `/var/run/secrets/dbaas-declarative/redis`. The secrets backend reads `metadata.json` and `connectionProperties.json` from these fixed directories. Pods start only after the operator has created the Secrets, because the volumes are required. If a Secret never appears, the pod stays in `ContainerCreating` with a `FailedMount` event.

**Note**: `volumes` and `volumeMounts` are lists, so overriding them replaces the defaults. Keep the `dbaas-declarative-postgresql` and `dbaas-declarative-redis` entries from `values.yaml` when you override these parameters.

When `dbaasDeclarative.enabled` is `true`:

* The secrets backend and the custom preinstall job do not request the metadata and broker databases from the DBaaS REST API. The preinstall job skips database creation, reading the M2M token, and granting permissions. Its only remaining action is deleting the `metadata-secret` and `broker-url-secret` secrets, which exist only if they were created by specific configurations in very old Qubership Airflow versions. On a new installation, you can disable the job with `customPreinstallJob.enabled: false`.
* `DBAAS_PG_MICROSERVICE_NAME` and `DBAAS_REDIS_MICROSERVICE_NAME` are not used. Set the microservice names in `dbaasDeclarative.postgresql.microserviceName` and `dbaasDeclarative.redis.microserviceName`.
* The aggregator creates the databases with `backupDisabled=false`, and the database owner is the classifier `microserviceName`. `DBAAS_PG_DB_OWNER`, `DBAAS_REDIS_DB_OWNER`, and `DBAAS_*_BACKUP_DISABLED` have no effect.
* The chart does not render a `DatabaseAccessPolicy`. Airflow pods read the Secrets and never call DBaaS, so they need no grants.
* The classifier, type, and Secret name are immutable properties of the resources. To change them, delete and recreate the resource.

### Airflow Connections with Declarative DBaaS

PostgreSQL connections are defined in the same `qs_secrets_backend_params` parameter as in [DBaaS Integration for Airflow Connections](#dbaas-integration-for-airflow-connections). For each `<connection_name>_dbaas` entry with `type: postgresql`, the chart also renders an `InternalDatabase` and a `DatabaseSecretClaim`. The `classifier` field is required. `namePrefix` and `settings` are passed to the resources. `dbOwner`, `backupDisabled`, and `originService` are ignored, except for connections in `existingConnections`.

The resource names are `<fullname>-<name>`, and the Secret name is `<fullname>-dbaas-<name>`, where `<name>` is the connection name in lowercase with `-` instead of `_`. Mount each Secret in the `volumes` and `volumeMounts` parameters at `/var/run/secrets/dbaas-declarative/<name>`. The backend reads exactly this directory. For the connection `postgres_test_conn`:

```yaml
qs_secrets_backend_params:
  postgres_test_conn_dbaas:
    type: postgresql
    classifier:
      microserviceName: postgres-test-conn
      scope: service
config:
  secrets:
    backend_kwargs: "{{ .Values.qs_secrets_backend_params | toJson }}"
# Add these entries to the default volumes and volumeMounts
volumes:
  - name: dbaas-declarative-postgres-test-conn
    secret:
      secretName: '{{ include "airflow.fullname" . }}-dbaas-postgres-test-conn'
      defaultMode: 0400
volumeMounts:
  - name: dbaas-declarative-postgres-test-conn
    readOnly: true
    mountPath: /var/run/secrets/dbaas-declarative/postgres-test-conn
```

Mount the Secrets as required volumes. A pod then starts only after the operator has created the Secret, and a Secret that never appears shows up as a `FailedMount` event on a pod in `ContainerCreating`. With `optional: true`, the pod starts without the Secret, the backend does not wait for it, and tasks that use the connection fail with `AIRFLOW-8311` until the Secret is created. Only PostgreSQL connections are resolved from the operator Secrets. Redis and Kafka (MaaS) connections keep using the REST API.

### Using Databases Owned by Another Service

A database that another service created, possibly in another namespace, only needs a `DatabaseSecretClaim` on the Airflow side. List the connection in `dbaasDeclarative.existingConnections` and the chart skips the `InternalDatabase` for it. Use `postgresql`, `redis`, or the connection name from `qs_secrets_backend_params` without the `_dbaas` suffix.

```yaml
dbaasDeclarative:
  enabled: true
  existingConnections:
    - postgres_test_conn
qs_secrets_backend_params:
  postgres_test_conn_dbaas:
    type: postgresql
    originService: airflow-reader
    classifier:
      microserviceName: owner-svc
      scope: service
      namespace: owner-namespace
```

For the main databases, set the owner namespace in `dbaasDeclarative.postgresql.namespace` or `dbaasDeclarative.redis.namespace`.

The claim label `app.kubernetes.io/name` is the service name that DBaaS checks against the owner's access policy. For a connection, it is `originService` if the connection sets it, otherwise `dbaasDeclarative.serviceName`. It must differ from `classifier.microserviceName`.

For a database in another namespace, make sure that:

* Both namespaces are registered in the same composite structure in DBaaS.
* The owner creates a `DatabaseAccessPolicy` in the owner's namespace that grants the required role to the service name above.
* The dbaas-operator version supports claims with a `classifier.namespace` that differs from the claim namespace.

Until the composite and the policy exist, the claim reports `NamespaceNotInComposite` or `AccessPolicyNotReady` and keeps retrying; the pods wait for the Secret mount. For details, refer to [Cross-Namespace Access](https://github.com/Netcracker/qubership-dbaas/blob/main/dbaas-operator/docs/resources/database-secret-claim.md#cross-namespace-access) in the dbaas-operator documentation.

### Switching an Existing Installation to Declarative DBaaS

An installation that was deployed with the REST API can be upgraded with `dbaasDeclarative.enabled: true`. The chart renders the same classifier as the preinstall job: the release namespace, `scope: service`, `isServiceDb: "true"`, and the microservice name. If it matches, the operator reuses the existing databases, and the Airflow data is kept. To make sure it matches:

* Set `dbaasDeclarative.postgresql.microserviceName` and `dbaasDeclarative.redis.microserviceName` to the values of `DBAAS_PG_MICROSERVICE_NAME` and `DBAAS_REDIS_MICROSERVICE_NAME`.
* Set the `namePrefix` parameters to the values of `DBAAS_PG_DB_NAME_PREFIX` and `DBAAS_REDIS_DB_NAME_PREFIX` respectively, if they were set.
* After the upgrade, compare the database names in the new Secrets with the previous ones (the `name` field of `connectionProperties.json`).

A different classifier makes the operator create new, empty databases, and Airflow starts with an empty metadata database.

If the installation still has the `metadata-secret` and `broker-url-secret` secrets, which only very old Qubership Airflow versions create in some configurations, keep `customPreinstallJob` enabled for this upgrade so that it deletes them, or delete them manually. Otherwise, you can disable the job.

Switching back to the REST API (`dbaasDeclarative.enabled: false`) removes the operator resources from the release. Before you do it on an installation with data, check in the dbaas-operator documentation what deleting an `InternalDatabase` does to the physical database.

### Troubleshooting Declarative DBaaS

Check the state of the resources and their reasons:

```bash
kubectl get internaldatabases,databasesecretclaims -n <airflow_namespace>
kubectl describe databasesecretclaim <fullname>-postgresql -n <airflow_namespace>
```

For the reasons, refer to [Status and Troubleshooting](https://github.com/Netcracker/qubership-dbaas/blob/main/dbaas-operator/docs/status-and-troubleshooting.md) in the dbaas-operator documentation. A claim that stays in `Processing` usually means that the operator cannot write the Secret, so check the Role and RoleBinding. For the secrets backend errors `AIRFLOW-8311` and `AIRFLOW-8312`, refer to the [troubleshooting guide](/docs/public/troubleshooting.md).

## DBaaS Integration for Airflow Connections

With the [platform-provided DBaaS integration package for Airflow](/docker/dbaasintegrationpackage/qsdbaasintegration/dbaas_secrets_backend.py), it is also possible to get Airflow connections from DBaaS (**at the moment, only Postgres connections are supported**). To do so, it is necessary to specify the `config.backend.backend_kwargs` parameter, along with `config.backend.kwargs`. In `config.backend.backend_kwargs`, it is necessary to specify the [data for DBaaS request](https://github.com/Netcracker/qubership-dbaas/blob/main/docs/rest-api.md#get-or-create-new-database) in JSON format as a string. The data should be specified in the JSON field with "${connection_name}_dbaas" name. The `config.backend.backend_kwargs` parameter supports helm templating, so you can specify the data for DBaaS request separately in yaml format and convert it to JSON using helm functions. For example, for connections `postgres_test_conn_1` and `postgres_test_conn_2`:

```yaml
qs_secrets_backend_params:
  postgres_test_conn_1_dbaas:
    namePrefix: conn_test_1
    backupDisabled: "true"
    type: postgresql
    dbOwner: conn_test1
    originService: conn_test1
    classifier:
      namespace: airflow-test
      scope: service
      microserviceName: conn_test1
      isServiceDb: "true"
  postgres_test_conn_2_dbaas:
    namePrefix: conn_test_2
    backupDisabled: "true"
    type: postgresql
    dbOwner: conn_test2
    originService: conn_test2
    classifier:
      namespace: airflow-test
      scope: service
      microserviceName: conn_test2
      isServiceDb: "true"
config:
  secrets:
    backend: qsdbaasintegration.dbaas_secrets_backend.DBAASSecretsBackend # used by default
    backend_kwargs: "{{ .Values.qs_secrets_backend_params | toJson }}"
```

**Note**: By default, if the database does not exist, the request to DBaaS goes to the `/api/v3/dbaas/{airflow_namespace}/databases` address, where `{airflow_namespace}` is the Airflow installation namespace. It is possible to change the request address to the namespace specified in the classifier by setting the `DBAAS_CONN_NAMESPACE_FROM_CONFIG` parameter to "true".

**Note**: It is possible to enable more logging in the DBaaS integration package by setting the `DBAAS_INTEGRATION_LOG_LEVEL` environment variable to `DEBUG`. The `config.logging.logging_level` parameter must also be set to debug in this case.

**Note**: When file with value of configuration parameter is not found, DBaaS secrets backend will try to read configuration parameters from environment variables. For example, when `/var/run/secrets/airflow/DBAAS_PASSWORD` file is not found, secrets backend will try reading files from `DBAAS_PASSWORD` environment variable. So if using secrets as environment variables is no concern, `extraEnvFrom` can be used instead of `volumes/volumeMounts/extraVolumes/extraVolumeMounts`.

### MaaS Integration for Airflow Connections

[Platform-provided DBaaS integration package for Airflow](/docker/dbaasintegrationpackage/qsdbaasintegration/dbaas_secrets_backend.py) also allows to get Kafka connections from MaaS. The approach works mostly the same as with DBaaS connection, but the structure of JSON connection config is a bit different. To get Kafka connection, it is necessary to specify the data [for MaaS request](https://github.com/Netcracker/qubership-maas/blob/main/docs/rest-api.md#get-or-create-kafka-topic) to `{maas_host}/api/v1/kafka/topic` in the `maas_request_data` field, additional properties for connection in the `connection_properties` field (is used to fill the extra field of the connection, can be used to overwrite the properties received from MaaS) and the connection type in the `maas_type` field. All these three fields should be added to the field with "${connection_name}_maas" name. 

Following is an example for connection with name `kafka_test_conn`:

```yaml
qs_secrets_backend_params:
  kafka_test_conn_maas:
    maas_request_data:
      instance: kafkaone
      name: airflowtestkafkatestopic
      replicationFactor: 3
      retention.ms: 1000
      classifier:
        namespace: local
        name: airflowtestkafkatestopic
    connection_properties:
      group.id: testgroup
      auto.offset.reset: earliest
      enable.auto.offset.store: false
      session.timeout.ms: 30000
    maas_type: kafka
config:
  secrets:
    backend: qsdbaasintegration.dbaas_secrets_backend.DBAASSecretsBackend # used by default
    backend_kwargs: "{{ .Values.qs_secrets_backend_params | toJson }}"
```

Since Airflow Kafka connection does not include topic, the topic name is not passed to the connection. The following fields are taken from the MaaS response and added to the Kafka connection extra field: `bootstrap.servers`, `sasl.username`, `sasl.password`, `sasl.mechanism`, `security.protocol`.

**Note**: By default, the `X-Origin-Namespace` header of the MaaS request is the same as the namespace in MaaS classifier. To use the Airflow namespace, it is possible to set the `MAAS_CONN_NAMESPACE_FROM_CONFIG` parameter to `false`.

**Note**: As with DBaaS, additional logging can be enabled by setting the `DBAAS_INTEGRATION_LOG_LEVEL` environment variable to `DEBUG`. The `config.logging.logging_level` parameter must also be set to debug in this case.

**Note**: When using m2m authentication for MaaS on a pre-created kafka instance, you must ensure that airflow worker service accounts have all required permissions on MaaS side.

## Reading Sensitive Data from Files Instead of Environment Variables

Sometimes for better compliance with CIS/OWASP recommendations, it might be required to avoid storing sensitive data in environment variables. The below two sections provide the information on how this can be achieved.

### DBaaS Integration Package

**Note**: This configuration is applied by default.

When using DBAASSecretsBackend secrets backend, airflow system connections to redis/postgres are not stored in environment variables as they are retrieved from DBaaS. It is possible to configure the same for custom redis/PG/kafka connections. As for DBaaS credentials and other parameters, they are also read from files by default. In addition to it, DBaaS integration package allows to read other airflow sensitive configuration options from files that can be mounted into the pods. These sensitive configuration options include:

* [Airflow fernet key](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#fernet-key)
* [API Server secret key](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#secret-key)
* [JWT Secret](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#jwt-secret)
* [Keycloak client secret](https://airflow.apache.org/docs/apache-airflow-providers-keycloak/stable/configurations-ref.html#client-secret) for UI/API authentication (works for keycloak provider/QS modified keycloak provider integrations).

In this approach, secrets with this data that are normally created by the chart are used (but they are not used for environment variables). For this approach, it is necessary to specify the following:

```yaml
env: # Pass these parameters for DBaaS secrets backend to know that they should be loaded from files
...
  - name: AIRFLOW__DATABASE__SQL_ALCHEMY_CONN_SECRET
    value: airfow_pg_main_conn
  - name: AIRFLOW__CORE__SQL_ALCHEMY_CONN_SECRET
    value: airfow_pg_main_conn
  - name: AIRFLOW__CELERY__BROKER_URL_SECRET
    value: airfow_celery_redis_main_conn
  - name: AIRFLOW__CORE__FERNET_KEY_SECRET
    value: fernet-key
  - name: AIRFLOW__API__SECRET_KEY_SECRET
    value: api-secret-key
  - name: AIRFLOW__API_AUTH__JWT_SECRET_SECRET
    value: jwt-secret
...
volumes: # Add volumes with sensitive data to all airflow containers
...
  - name: emptyvolume1
    emptyDir: {}
  - name: dbaas-connection-params-main
    secret:
      secretName: dbaas-connection-params-main
      defaultMode: 0400
  - name: fernet-key
    secret:
      secretName: airflow-fernet-key
      defaultMode: 0400
  - name: jwt-secret
    secret:
      secretName: airflow-jwt-secret
      defaultMode: 0400
  - name: api-secret-key
    secret:
      secretName: airflow-api-secret-key
      defaultMode: 0400
...
volumeMounts: # Mount the volumes to all airflow containers
  - name: emptyvolume1
    mountPath: /tmp
  - name: dbaas-connection-params-main
    mountPath: /var/run/secrets/airflow
    readOnly: true
  - name: fernet-key
    mountPath: /var/run/secrets/airflow-keys/fernet-key
    subPath: fernet-key
    readOnly: true
  - name: api-secret-key
    mountPath: /var/run/secrets/airflow-keys/api-secret-key
    subPath: api-secret-key
    readOnly: true
  - name: jwt-secret
    mountPath: /var/run/secrets/airflow-keys/jwt-secret
    subPath: jwt-secret
    readOnly: true
...
enableBuiltInSecretEnvVars: # Disable passing sensitive information as envs since they are loaded from files
...
  AIRFLOW__CORE__FERNET_KEY: false
  AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: false
  AIRFLOW_CONN_AIRFLOW_DB: false
  AIRFLOW__API__SECRET_KEY: false
  AIRFLOW__API_AUTH__JWT_SECRET: false
  AIRFLOW__CELERY__BROKER_URL: false
...

```

Additionally, by default, secrets backend will fall back to [Airflow Local Filesystem Secrets Backend](https://airflow.apache.org/docs/apache-airflow/stable/security/secrets/secrets-backend/local-filesystem-secrets-backend.html) when configurations/connections/variables are not found. Because of this, it is possible to pass files with configurations/connections/variables using volumes/volumeMounts parameters (or extraVolumes/exraVolumeMonts parameters, if you want to pass these files only to some containers). Parameters for Airflow Local Filesystem Secrets Backend can be passed in qs_secrets_backend_params along with connections definitions, for example:

```yaml
qs_secrets_backend_params:
  connections_file_path: /airflowdata/connections.json
  postgres_test_conn_1_dbaas:
    namePrefix: conn_test_1
    backupDisabled: "true"
    type: postgresql
    dbOwner: conn_test1
    originService: conn_test1
    classifier:
      namespace: airflow-test
      scope: service
      microserviceName: conn_test1
      isServiceDb: "true"
...
config:
  secrets:
    backend: qsdbaasintegration.dbaas_secrets_backend.DBAASSecretsBackend
    backend_kwargs: "{{ .Values.qs_secrets_backend_params | toJson }}"
```

If falling back to Airflow Local Filesystem Secrets Backend is not needed, it can be disabled by setting `LOCAL_FILESYSTEM_BACKEND` `dbaas-connection-params-main` secret parameter or environment variable to `False`.

### Non-DBaaS Configuration

Non-DBaaS configuration without reading sensitive information from environment variables is currently not provided by Qubership platform. However, it is possible to do this similarly with DBaaS approach. For this, it is necessary to do the following:
* Implement [custom secrets backend](https://airflow.apache.org/docs/apache-airflow/stable/security/secrets/secrets-backend/index.html#roll-your-own-secrets-backend). All sensitive configuration option can be retrieved using custom secrets backend instead of environment variables. 
* Configure the default parameters to pass sensitive information not as environment variables. For this, it is necessary to disable corresponding environment variables at `enableBuiltInSecretEnvVars`. For passing information to secrets backend, it is possible to use the  `env`/`volumes`/`volumeMounts` parameters.

## Creating a Secret for Custom Keycloak Client Registration

If you have a custom Keycloak that creates clients based on kubernetes secrets, it can be done using the `extraSecrets` parameter. 

For example,

```yaml
extraSecrets:
  'airflow3-client-credentials':
    labels:
      core.qubership.com/secret-type: m2m
    stringData: |
      name: 'airflow3'
      username: 'airflow3'
      password: 'airflow_password'
```

**Note**: The `extraSecrets` parameter supports templating, so it is possible to generate a random password.

```yaml
extraSecrets:
  'airflow3-client-credentials':
    labels:
      core.qubership.com/secret-type: m2m
    stringData: |
      name: 'airflow3'
      username: 'airflow3'
      password: '{{ randAlphaNum 64 }}'
```

If needed, it is possible to access the created secret within Airflow pods. For example, using the `extraEnv` parameter, it is possible to access the secret values as environment variables.

```yaml
extraEnv: |
      - name: M2M_SECRET_USERNAME
        valueFrom:
          secretKeyRef:
            name: airflow3-client-credentials
            key: username
```

## Specifying External Broker

You can use Airflow with Celery executor with Redis or RabbitMQ. To connect to external Redis, you must specify the `data.brokerUrl` parameter, for example `redis://default:redis2@redis:6379/2`.

To use external RabbitMQ, the `data.brokerUrl` parameter must be specified, for example `amqp://admin:admin@rabbitmq.rabbitmq.svc:5672`.

**Note**: If you do not want to use default RabbitMQ vhost, you can specify it too, for example, `amqp://admin:admin@rabbitmq.rabbitmq.svc:5672/custom_vhost_name`, however this vhost must be manually created.

## Specifying SSL Connections to Redis and Postgres

For some SSL PG/Redis configurations, SSL certificates must be available inside some Airflow pods. You can add certificates to Airflow pods during image building or using `extraSecrets` and `{{component name}}.extraVolumes`/`{{component name}}.extraVolumeMounts` parameters. For example, mounting certificates in workers:

```yaml
extraSecrets:
  sslkey:
    data: >
      root.crt:
      certcontent
  rediskey:
    data: >
      cacert.crt:
      certcontent
...
workers:
  celery:
    extraVolumeMounts:
      - name: sslkey
        mountPath: /home/airflow/certs/root.crt
        subPath: root.crt
        readOnly: true
      - name: rediskey
        mountPath: /home/airflow/certs/cacert.crt
        subPath: cacert.crt
        readOnly: true      
    extraVolumes:
      - name: sslkey
        secret:
          secretName: sslkey
      - name: rediskey
        secret:
          secretName: rediskey  
```

**Note**: It is possible to use `volumes` and `volumeMounts` parameters instead. They add volumes/volumemounts for all Airflow containers.

### Redis Connection Configuration

Two different helm chart parameters allow specifying Redis connection separately:

* `data.brokerUrlSecretName` - This parameter allows specifying the Redis secret to use. The secret must contain the `connection` field with Redis connection.
* `data.brokerUrl` - This parameter allows specifying the Redis connection. To use it, `data.brokerUrlSecretName` must be set to `~`.

**For using Redis without SSL, the connection must look like the following**:

* `redis://user:password@redis.host.addres:6379`

**For using Redis with SSL but without CA check, the connection must look like the following**:

* `rediss://user:password@redis.host.addres:6379`
or
* `rediss://user:password@redis.host.addres:6379?ssl_cert_reqs=CERT_NONE`

**For using Redis with SSL and with CA check, the connection must look like the following**:

* `rediss://user:password@redis.host.addres:6379?ssl_cert_reqs=CERT_REQUIRED`

**For using Redis with SSL and with CA check and specifying a local certificate for checking, the connection must look like the following**:

* `rediss://user:password@redis.host.addres:6379?ssl_cert_reqs=CERT_REQUIRED&ssl_ca_certs=/local/path/to/cacert.pem`

**Note**: When using SSL Redis CA check, a certificate can be added only to worker/scheduler pods.

### Postgres Connection Configuration

Two different helm chart parameters allow specifying the Postgres connection separately:

* `data.metadataSecretName`—This parameter allows specifying the PG secret to use. The secret must contain the `connection` field with PG connection.
* `data.metadataConnection`—This parameter allows specifying PG connection parameters. To use it, `data.metadataSecretName` must be set to `~`.

For SSL configuration, the `data.metadataConnection.sslmode` parameter is responsible (or the last part of PG connection, for example, `postgresql://user:password@pg.url.address:5432/dbname?sslmode=verify-ca`).

* For using PG without SSL, this parameter must be set to `disable`. 
* For enabling SSL but disabling CA check, this parameter must be set to `require`. 
* For enabling SSL with CA check, this parameter must be set to `verify-ca` (CA certificate can be added to the /home/airflow/.postgresql/root.crt file).
* For enabling SSL with CA check and custom local certificate location, this parameter must be set to `verify-ca&sslrootcert=/path/to/local/cert/root.crt`.

**Note**: When using SSL PG with CA check, a certificate should be added to all Airflow component pods.

### Getting CA Certificate From Cert-Manager

It is possible to create a secret containing ca-cert using [cert-manager](https://cert-manager.io/). To do so, the following configuration is available:

```yaml
certManagerIntegration:
  ## Enabling
  enabled: false
  ## Secret name
  secretName: airflow-services-tls-certificate
  duration: 365
  ## for future use
  subjectAlternativeName:
    additionalDnsNames: [ ]
    additionalIpAddresses: [ ]
  ## cluster issuer with CA
  clusterIssuerName: ~
```

Note that in this case, cert-manager must be installed in the cluster. In case `certManagerIntegration.enabled` is set to `true`, the cert manager creates a secret containing ca-cert from clusterIssuer with `certManagerIntegration.clusterIssuerName` in the ca.crt field with the name, `certManagerIntegration.secretName`. For example, to create a secret with `ca.crt` and use it for Redis connection certificate verification, you must specify the the following parameters:

```yaml
...
data:
  metadataConnection:
...
  brokerUrl: rediss://default:redispwd@dbaas-airflow2.redis:6379?ssl_cert_reqs=CERT_REQUIRED&ssl_ca_certs=/home/airflow/certs/ca.crt
...
workers:
  celery:
    extraVolumeMounts:
      - name: rediskey
        mountPath: /home/airflow/certs/ca.crt
        subPath: ca.crt
        readOnly: true      
    extraVolumes:
      - name: rediskey
        secret:
          secretName: airflow-services-tls-certificate
...
certManagerIntegration:
  enabled: true
  secretName: airflow-services-tls-certificate
  duration: 365
  subjectAlternativeName:
    additionalDnsNames: [ ]
    additionalIpAddresses: [ ]
  clusterIssuerName: qa-issuer-self

```

### Using SSL with Connections Received from DBaaS

For Redis and PG connections, it is possible to use SSL when connections are received from DBaaS. By default, when Redis or PG connections have TLS enabled, the certificate verification is disabled. To enable it, it is possible to use the `DBAAS_SSL_VERIFICATION_MAIN` environment variable that should be available in Airflow pods.

|`DBAAS_SSL_VERIFICATION_MAIN` value|Postgres connections effect|Redis connections effect|
|---|---|---|
|`DISABLED`|No certificate check|No certificate check|
|`ENABLED`|Certificate check based on default PG trusted roots' location (`/home/airflow/.postgresql/root.crt`) needs to be added to the image|Use the default redis python client trusted roots|
|`CERT_PATH:system`|Certificate check based on the default OS trusted roots|Use the default redis python client trusted roots|
|`CERT_PATH:/custom/certificate/path`|Certificate check based on custom trusted roots|Certificate check based on custom trusted roots|

For example, to use the cert-manager certificate for SSL verification, the parameters can be specified as follows:

```yaml
extraSecrets:
  'dbaas-connection-params-main':
    stringData: |
      DBAAS_HOST: 'insert.api.dbaas.addres.here.svc'
      DBAAS_USER: 'insert dbaas user here'
      DBAAS_PASSWORD: 'insert dbaas password here'
      DBAAS_PG_DB_OWNER: 'insert dbaas pg owner here'
      DBAAS_PG_BACKUP_DISABLED: 'true'
      DBAAS_PG_MICROSERVICE_NAME: 'insert pg microservice name here'
      DBAAS_REDIS_DB_OWNER: 'insert dbaas redis password here'
      DBAAS_REDIS_BACKUP_DISABLED: 'true'
      DBAAS_REDIS_MICROSERVICE_NAME: 'insert redis microservice name here'
      AIRFLOW_EXECUTOR: '{{ .Values.executor }}'
      MAAS_HOST: 'insert.api.maas.addres.here.svc'
      MAAS_USER: 'insert maas user here'
      MAAS_PASSWORD: 'insert maas password here'
      DBAAS_SSL_VERIFICATION_MAIN: 'CERT_PATH:/home/airflow/certs/ca.crt'
certManagerIntegration:
  enabled: true
  secretName: airflow-services-tls-certificate
  duration: 365
  subjectAlternativeName:
    additionalDnsNames: [ ]
    additionalIpAddresses: [ ]
  clusterIssuerName: common-cluster-issuer
volumeMounts:
  - name: commoncert
    mountPath: /home/airflow/certs/ca.crt
    subPath: ca.crt
    readOnly: true      
volumes:
  - name: commoncert
    secret:
      secretName: airflow-services-tls-certificate
```

## Enabling TLS on airflow UI inside kubernetes

It is possible to enable TLS on Airflow web UI directly inside kubernetes. For this, Airflow API server needs TLS key and certificate. TLS key and certificate can be requested from cert-manager using `certManagerIntegration.enabled` parameter. By default, it creates the secret `airflow-services-tls-certificate` with TLS certificate, TLS key and CA certificate. Alternatively, TLS key and certificate can be specified using `extraSecrets` parameter. After this, it is necessary to mount the certificates into webserver pod and specify the certificates in API server using `config.webserver.web_server_ssl_cert` and `config.webserver.web_server_ssl_key` (or `config.api.ssl_cert` and `config.api.ssl_key`). Also, it is necessary to specify the HTTPS scheme for API server liveness, readiness, and startup probes. Since in Airflow 3 workers go to airflow API server, workers must also have access to the TLS certificate and `execution_api_server_url` must be redirected to https. If using kubernetes with NGINX ingress controller, it is possible to pass annotations for ingress controller to work with TLS backend, for example:

```yaml
# airflow-install-namespace here should be replaced with the namespace where airflow is installed.
ingress:
  apiServer:
    annotations:
      nginx.ingress.kubernetes.io/backend-protocol: HTTPS
      nginx.ingress.kubernetes.io/proxy-ssl-verify: 'on'
      nginx.ingress.kubernetes.io/proxy-ssl-name: airflow-webserver.airflow-install-namespace # airflow-webserver must be replaced with ${{airflowname}}-webserver.
      nginx.ingress.kubernetes.io/proxy-ssl-secret: airflow-install-namespace/airflow-services-tls-certificate
workers:
  celery:
    extraVolumeMounts:
      - name: certs
        mountPath: /home/airflow/certs/
        readOnly: true
    extraVolumes:
      - name: certs
        projected:
          sources:
            - secret:
                name: airflow-services-tls-certificate
    env:
     - name: REQUESTS_CA_BUNDLE
       value: /home/airflow/certs/ca.crt
     - name: SSL_CERT_FILE
       value: /home/airflow/certs/ca.crt
apiServer:
  extraVolumeMounts:
    - name: certs
      mountPath: /home/airflow/certs/
      readOnly: true
  extraVolumes:
    - name: certs
      projected:
        sources:
          - secret:
              name: airflow-services-tls-certificate
  livenessProbe:
    scheme: HTTPS
  readinessProbe:
    scheme: HTTPS
  startupProbe:
    scheme: HTTPS
config:
  core:
    execution_api_server_url:  https://airflow-api-server:8080/execution/
  webserver:
    web_server_ssl_cert: /home/airflow/certs/tls.crt
    web_server_ssl_key: /home/airflow/certs/tls.key
certManagerIntegration:
  clusterIssuerName: common-cluster-issuer
  enabled: true
```

For enabling TLS on ingress itself, please refer to [Enabling HTTPS for Airflow Ingresses](#enabling-https-for-airflow-ingresses).

### Re-encrypt Route In Openshift Without NGINX Ingress Controller

Automatic re-encrypt Route creation is not supported out of box, need to perform the following steps:

1. Disable Ingress in deployment parameters: `ingress.apiServer.enabled: false`.

   Deploy with enabled apiServer Ingress leads to incorrect Ingress and Route configuration.

2. Create Route manually. You can use the following template as an example:

   ```yaml
   kind: Route
   apiVersion: route.openshift.io/v1
   metadata:
     annotations:
       route.openshift.io/termination: reencrypt
     name: <specify-uniq-route-name>
     namespace: <specify-namespace-where-airflow-is-installed>
   spec:
     host: <specify-your-target-host-here>
     to:
       kind: Service
       name: <airflow-api-server-service-name-for-example-airflow-webserver>
       weight: 100
     port:
       targetPort: http
     tls:
       termination: reencrypt
       destinationCACertificate: <place-CA-certificate-here-from-airflow-api-server-TLS-secret>
       insecureEdgeTerminationPolicy: Redirect
   ```

**Note**: If you can't access the apiserver host after Route creation because of "too many redirects" error, then one of the possible root
causes is, there is HTTP traffic between balancers and the cluster. To resolve that issue it is necessary to add the Route name to
the exception list at the balancers.

**Note** It might be possible to create the route in openshift automatically using annotations like `route.openshift.io/destination-ca-certificate-secret` and `route.openshift.io/termination: "reencrypt"` but this approach was not tested.

## Airflow Logging Config Classes

Airflow logging config class is a python file with logging configuration. An additional logging config class is added to the Airflow image. However, it is still possible to use the Airflow provided logging config class if required. Logging config classes can use the Airflow configuration parameters to change the overall Airflow logging behavior.

**Note**: In the default and added Airflow logging config classes, it is possible to use the `config.logging.extra_logger_names` parameter. The loggers specified in this parameter print its messages in the console with the Airflow log format. It can be set using the `config.logging.log_format` or `config.logging.colored_log_format` parameters. For example, it can be useful to add `gunicorn.access` here to have gunicorn access logs to be printed with the Airflow logging prefix. It changes messages like the following: 

```
10.105.32.131 - - [24/Aug/2021:14:50:25 +0000] "GET /health HTTP/1.1" 200 187 "-" "kube-probe/1.18"
```

to

```
[2021-08-24 14:50:25,509][glogging.py:349][INFO]10.101.32.131 - - [24/Aug/2021:14:50:25 +0000] "GET /health HTTP/1.1" 200 187 "-" "kube-probe/1.18"
```

For more information, refer to [https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#extra-loggers](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#extra-loggers).

**Note**: The gunicorn access logs can be modified by adding `--access-logformat` to apiserver arguments. 

For example:

```yaml
apiServer:
...
  args: ["bash", "-c", "exec airflow api-server --access-logformat '%(t)s %(h)s %(l)s %(u)s
              \"%(r)s\" %(s)s %(b)s \"%(f)s\" \"%(a)s\"'"]
...
```

### Default Logging Config Class

With the default Airflow logging config class and with default Airflow configuration, the root logs are written to stdout. The task logs, DAG parsing, and processing logs are written to the filesystem. 
By default, with **celery executor**, `workers.celery.persistence.enabled` is set to `true` and Airflow workers are deployed as a statefulset and require storage class for logs. Otherwise, the task logs are not available in the Airflow Web UI.
By default, with **Kubernetes executor**, task logs are stored in task worker pods and are available in the Web UI only during the task execution. Hence, to persist the logs, an additional configuration is required. The following two options are available and tested. 

To enable the default logging configuration, it is necessary to specify the following:

```yaml
airflowLocalSettings: >-
  {{- if semverCompare ">=2.2.0" .Values.airflowVersion }}

  {{- if not (or .Values.webserverSecretKey .Values.webserverSecretKeySecretName) }}

  from airflow.www.utils import UIAlert


  DASHBOARD_UIALERTS = [
    UIAlert(
      'Usage of a dynamic webserver secret key detected. We recommend a static webserver secret key instead.'
      ' See the <a href='
      '"https://airflow.apache.org/docs/helm-chart/stable/production-guide.html#webserver-secret-key">'
      'Helm Chart Production Guide</a> for more details.',
      category="warning",
      roles=["Admin"],
      html=True,
    )
  ]

  {{- end }}

  {{- end }}
config:
  logging:
    logging_config_class: ""
    task_log_reader: task
    task_log_prefix_template: ""
```

**Note**: These options are also available for Celery executor, but are not tested.

#### Using S3 Remote Storage for Storing Task Logs with Kubernetes Executor

**Note**: For S3 logging, it is necessary to ensure that the Amazon provider is added to the Airflow image.

Firstly, it is required to create an S3 bucket for Airflow logs in S3 storage.

Secondly, it is required to add an S3 connection to Airflow. For example, with name `test_s3` and with the following URI:
`aws://miniouser:miniopassword@/?endpoint_url=http%3A%2F%2Fminio.url.address%3A80&region_name=eu-central-1`.

Thirdly, it is necessary to add an S3 logging configuration in the Airflow configuration:

```yaml
config:
...
  logging:
    remote_logging: 'True'
    remote_base_log_folder: s3://source
    remote_log_conn_id: test_s3
    encrypt_s3_logs: 'False'
```

After this, the Airflow task logs are added to the /source bucket in S3 and the logs are available through the Airflow UI. 

**Note**: [delete_local_logs](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#delete-local-logs) configuration parameter can be used to remove local logs.

**Note**: For S3 connection, is possible to use https address. For additional TLS certificate validation configuration, it is possible to use extra `verify` field: it is possible to set it to `false` to ignore certificate validation, or to `/path/to/your/ca.pem` in order to use custom CA cert bundle. Here is an example of such connection in URI format: `aws://user:pwd@/?region_name=eu-central-1&endpoint_url=https%3A%2F%2Fmy.s3.addr%3A443&verify=%2Fpath%2Fto%2Fmy.cert.pem`. If needed, you can mount the custom secret with a CA cert using `extraSecrets`, `extraVolumes`, `extraVolumeMounts` parameters. It is done in the similar way as in [Keycloak With TLS](#keycloak-with-tls) , however, you will need to mount certificates both in apiserver and in workers.

#### Storing Task Logs with Kubernetes Executor in Read Write Many PVC

You can specify an external storage class for PVC and the PVC is created automatically. The storageClass in this case must support remote storage that is accessible from all K8s cluster nodes. The parameters for installation in this case are:

```yaml
logs:
  persistence:
    enabled: true
    storageClassName: nfs-external 
    size: 10Gi
```

Alternatively, it is also possible to store logs in a precreated PVC. For this, the PV must be of the readwritemany type and also must be accessible from all Airflow K8 nodes. For example, NFS/glusterfs.

Firstly, it is necessary to manually pre-create PV and PVCs with the read-write many access mode, for example:

```yaml
#PV
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: task-pv-claim
spec:
  storageClassName: externalsorageclass
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 30Gi
```

After this, the following must be set in the deployment parameters:

```yaml
logs:
  persistence:
    enabled: true
    # Volume size for logs
    size: 10Gi
    existingClaim: task-pv-claim
```

**Note**: With this, the configuration scheduler must also have access to the readwritemany PVC.

### Enabling Custom Logging Config Class

**WARNING: This section is deprecated and might be removed in the future. Additionally, writing task logs to stdout at the moment is not supported for airflow 3.**.

It is possible to enable the `QS_DEFAULT_LOGGING_CONFIG` logging config class, which comes with the qubership chart: 

```yaml
...
config:
...
  logging:
...
    logging_config_class: airflow_local_settings.QS_DEFAULT_LOGGING_CONFIG
...
airflowLocalSettings:  |-
    {{ .Files.Get "qs_files/qs_platform_logging_config.py" }}
...
```

It can be used to propagate the logs to stdout. It also allows to set the custom logging formatting for task logs.

For **celery executor**, custom logging config class allows:

* To write logs both to stdout and to filesystem. To do so, it is necessary to specify:

`workers.celery.persistence.enabled=true`

```yaml
...
airflowLocalSettings:  |-
    {{ .Files.Get "qs_files/qs_platform_logging_config.py" }}
...
config:
...
  logging:
    qs_logging_type: stdoutfilesystem
    remote_logging: '{{- ternary "True" "False" .Values.elasticsearch.enabled }}'
    colored_console_log: 'False'
    task_log_reader: task
    audit_log_level: INFO
    logging_config_class: airflow_local_settings.QS_DEFAULT_LOGGING_CONFIG
    task_log_prefix_template: "[DAG_ID]:'{{ \"{{ ti.dag_id }}\" }}' [TASK_ID]:'{{ \"{{ ti.task_id }}\" }}' [TIMESTAMP]:'{{ \"{{ ts }}\" }}' [TRY_NUMBER]:'{{ \"{{ ti.try_number }}\" }}'"
```

* To write logs only to stdout. To do so, it is necessary to specify:

```yaml
...
workers:
  celery:
    persistence:
      enabled: false
airflowLocalSettings:  |-
    {{ .Files.Get "qs_files/qs_platform_logging_config.py" }}
...
config:
...
  logging:
    remote_logging: '{{- ternary "True" "False" .Values.elasticsearch.enabled }}'
    colored_console_log: 'False'
    audit_log_level: INFO
    qs_logging_type: stdout
    logging_config_class: airflow_local_settings.QS_DEFAULT_LOGGING_CONFIG
    task_log_reader: stdout_task
    task_log_prefix_template: "[DAG_ID]:'{{ \"{{ ti.dag_id }}\" }}' [TASK_ID]:'{{ \"{{ ti.task_id }}\" }}' [TIMESTAMP]:'{{ \"{{ ts }}\" }}' [TRY_NUMBER]:'{{ \"{{ ti.try_number }}\" }}'"
```

For **Kubernetes executor**, it allows:

* To write logs to stdout, filesystem and to S3. To do so, it is necessary to specify:

```yaml
...
airflowLocalSettings:  |-
    {{ .Files.Get "qs_files/qs_platform_logging_config.py" }}
...
config:
...
  logging:
    remote_logging: 'True'
    remote_base_log_folder: s3://source
    remote_log_conn_id: test_s3
    encrypt_s3_logs: 'False'
    logging_config_class: airflow_local_settings.QS_DEFAULT_LOGGING_CONFIG
    qs_logging_type: stdoutfilesystem
```

**Note**: [delete_local_logs](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#delete-local-logs) configuration parameter can be used to remove local logs, so the logs will be present only in stdout and S3.

* To write logs only to stdout. To do so, it is necessary to specify:

```yaml
...
airflowLocalSettings:  |-
    {{ .Files.Get "qs_files/qs_platform_logging_config.py" }}
...
config:
...
  logging:
    remote_logging: 'False'
    remote_base_log_folder: s3://source
    remote_log_conn_id: test_s3
    encrypt_s3_logs: 'False'
    logging_config_class: airflow_local_settings.QS_DEFAULT_LOGGING_CONFIG
    qs_logging_type: stdout
    task_log_reader: stdout_task
```

**Note**: The prefix for the task logs in stdout can be specified using the `config.logging.task_log_prefix_template` parameter. These values are passed through the `tpl` function, so all are subject to being rendered as go templates. If you need to include a literal `{{` in a value, it must be expressed as follows:

```yaml
    a: '{{ "{{ not a template }}" }}'
``` 

The other prefixes that cannot be changed for other file-written logs in this case are:

* `[DAG Processing filename:/opt/airflow/dags/test_dag.py]` - For processing of custom DAG
* `[dag_processor_manager.log]` - For general DAG processing

With the `QS_DEFAULT_LOGGING_CONFIG` logging config class, it is also possible to use `config.logging.qs_processor_logging_level` and `config.logging.qs_dag_parsing_logging_level` to set logging levels for DAG processing and parsing separately.

### Audit Logs

When the `QS_DEFAULT_LOGGING_CONFIG` logging config class is used, the events related to audit are logged with the '[AUDIT]' mark.

For more information about audit logs, refer to [Airflow Audit Logs](/docs/public/audit-logs.md). Note that it is possible to configure the audit log level and format. 

For example:

```yaml
  logging:
    audit_log_level: DEBUG
    log_format_audit: '[%%(asctime)s][%%(filename)s:%%(lineno)d][%%(levelname)s][AUDIT] %%(message)s'
``` 

## Cleaning Airflow Database

It is possible to enable cronJob to clean airflow metadata database using `.Values.databaseCleanup.enabled` parameter. For more information, refer to _Official Airflow Documentation_ at [https://github.com/apache/airflow/blob/main/chart/docs/production-guide.rst#metadata-db-cleanup](https://github.com/apache/airflow/blob/main/chart/docs/production-guide.rst#metadata-db-cleanup). 
**Note**: Qubership Platform distribution enabling this cronJob will also enable additional prometheus alerts for this job, if monitoring is enabled.

## Cleaning Airflow Logs

In the default and `QS_DEFAULT_LOGGING_CONFIG` logging config classes with a Celery executor, task logs are stored in the persistence storage provided by Kubernetes. For cleaning the logs in the storage, the log Groomer Sidecar container can be deployed as a part of the Airflow installation. The parameters for the sidecar can be specified under `workers.celery.logGroomerSidecar` and `scheduler.logGroomerSidecar` in [Airflow values.yaml](/chart/helm/airflow/values.yaml). The `AIRFLOW__LOG_RETENTION_DAYS` environment variable can be used to specify the maximum age of the log files in the storage. By default, it is set to `15`.

With a Kubernetes executor, it is possible to set the policy for S3 storage to delete files in the logging bucket after the expiration time. If needed, it can be done with a python script using a custom pre-start job. The python3 script must look like the following:

```python
import boto3

def add_lificycle_policy():
    # specify connection parameters
    s3_resource = boto3.resource('s3',
                                 endpoint_url="http://minio-test.test.minio.address:80",
                                 aws_access_key_id="miniouser", aws_secret_access_key="miniopassword")
    airflow_logs_bucket = None
    for bucket in s3_resource.buckets.all():
        # specify bucket name
        if bucket.name == "airflow_logs_bucket":
            airflow_logs_bucket = bucket

    lifecycle_configuration = {
                                     'Rules': [
                                         {
                                             'Expiration': {
                                                 # specify expiration time
                                                 'Days': 1,
                                             },
                                             'Filter': {
                                                 # specify log folder name
                                                 'Prefix': 'fenrirk8s/',
                                             },
                                             'ID': 'TestOnly',
                                             'Status': 'Enabled',
                                         },
                                     ],
                                 }
    airflow_logs_bucket.LifecycleConfiguration().put(LifecycleConfiguration=lifecycle_configuration)


if __name__ == '__main__':
    add_lificycle_policy()
```

## Using Custom Pre-start Command for Pods

You can use the custom pre-start command for Airflow pods, however this command redefines the default command that starts the Airflow pod, so it is necessary to start the Airflow pod in the redefined command too. The following is an example for worker pods:

```yaml
...
workers:
  celery:
...
    args:
      - "bash"
      - "-c"
      # The format below is necessary to get `helm lint` happy
      - |-
        ls -al > teststart.log; \
        exec \
        airflow celery worker
...
```

**Note**: You can find the default commands that are used to start the pods in the [Qubership Airflow values.yaml](/chart/helm/airflow/values.yaml) file.

## Creating Custom Secrets

It is possible to create custom secrets using a Helm chart. In the following example, a custom secret is used to add a connection to Airflow pods:

```yaml
extraSecrets:
   '{{ .Release.Name }}-airflow-connections':
     stringData: |
       AIRFLOW_CONN_KUBERNETES_DEFAULT: 'kubernetes://?extra__kubernetes__namespace=default&extra__kubernetes__in_cluster=true'
extraEnvFrom: |
  - secretRef:
      name: '{{ .Release.Name }}-airflow-connections'
```

## Using Git DAG Bundle

Starting with Airflow 3, it is possible to use DAG bundles in Airflow. For more information about DAG Bundles, please refer to the _Official Airflow Documentation_ at [https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/dag-bundles.html](https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/dag-bundles.html).

Qubership Airflow image includes `apache-airflow-providers-git provider`, so it is possible to use Git DAG bundle. For more information about Git Dag Bundle, please refer to the _Official Airflow Documentation_ at [https://airflow.apache.org/docs/apache-airflow-providers-git/stable/bundles/index.html](https://airflow.apache.org/docs/apache-airflow-providers-git/stable/bundles/index.html). To configure Git DAG bundle in installation parameters, please refer to the following example:

```yaml
...
dag_bundle_config_list_def:
  - name: git_dags
    classpath: airflow.providers.git.bundles.git.GitDagBundle
    kwargs:
      tracking_ref: branch_with_dags
      git_conn_id: git_dags
      subdir: tests_dags_image/dags
integrationTests:
  enabled: true
config:
  dag_processor:
    dag_bundle_config_list: "{{ .Values.dag_bundle_config_list_def | toJson }}"
...
```
**Note**: Git Dag Bundle supports versioning, it is enabled by default. It can be disabled using `config.dag_processor.disable_bundle_versioning` parameter. For more information, please refer to the _Official Airflow Documentation_ at [https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#disable-bundle-versioning](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#disable-bundle-versioning).

### Configuring Git Connection for Git DAG Bundle

To use Git DAG Bundle, it is necessary to configure the git connection. For more information about configuring git connection, please refer to the _Official Airflow Documentation_ at [https://airflow.apache.org/docs/apache-airflow-providers-git/stable/connections/git.html](https://airflow.apache.org/docs/apache-airflow-providers-git/stable/connections/git.html). 

**Note**: When using HTTPS authentication, the connection parameters are used to form authenticated URL for `git` command. This means that when using environment variable, username/password must be URL-encoded twice. For example, for `username`/`pass@word` environment varible configuration would look like this:

```yaml
env:
...
  - name: AIRFLOW_CONN_GIT_DAGS
    value: git://https://username:pass%2540word@github.com%2FNetcracker%2Fqubership-airflow.git
...
```

## Using S3 DAG Bundle

Starting with Airflow 3, it is possible to use DAG bundles in Airflow. For more information about DAG Bundles, please refer to _[official airflow documentation](https://airflow.apache.org/docs/apache-airflow/stable/administration-and-deployment/dag-bundles.html)_.

Qubership Airflow image includes apache-airflow-providers-amazon provider, so it is possible to use S3 DAG bundle. To configure S3 DAG bundle in installation parameters, please refer to this example:
```yaml
dag_bundle_config_list_def:
  - name: s3_dags
    classpath: airflow.providers.amazon.aws.bundles.s3.S3DagBundle
    kwargs:
      aws_conn_id: s3_dags
      bucket_name: airflowdags
      prefix: dagfolder
config:
  dag_processor:
    dag_bundle_config_list: "{{ .Values.dag_bundle_config_list_def | toJson }}"
```

If needed, it is also possible to use templating in `dag_bundle_config_list_def`, for example:

```yaml
dag_bundle_config_list_def:
  - name: s3_dags
    classpath: airflow.providers.amazon.aws.bundles.s3.S3DagBundle
    kwargs:
      aws_conn_id: s3_dags
      bucket_name: airflowdags
      prefix: '{{ .Release.Name }}/dagfolder'
config:
  dag_processor:
    dag_bundle_config_list: '{{ tpl (.Values.dag_bundle_config_list_def | toJson) . }}'
```

**Note**: In this example, connection s3_dags can be specified using `AIRFLOW_CONN_S3_DAGS` environment variable.

If needed, it is possible to specify multiple DAG bundles.

**Note** Alternatively it is possible to use `dagProcessor.dagBundleConfigList` from [Airflow Helm Chart](https://airflow.apache.org/docs/helm-chart/stable/parameters-ref.html) to configure DAG bundles.

To configure DAG bundle refresh interval, it is possible to use `refresh_interval` in `kwargs` field. If not specified, global parameter [refresh_interval](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#refresh-interval) will be used (can be specified using `config` field), by default it is set to 300 seconds. However, this parameter only affects DAG processor, workers update code on each task start.

Currently, S3 DAG bundle does not support versioning (in order to support versioning, DAG Bundle must be able to fetch DAG code of certain version from any worker), meaning always the latest task code will be used.

For more information about DAG bundle, you can also refer to the source code of [S3 DAG bundle](https://github.com/apache/airflow/blob/main/providers/amazon/src/airflow/providers/amazon/aws/bundles/s3.py) and [base DAG bundle](https://github.com/apache/airflow/blob/main/airflow-core/src/airflow/dag_processing/bundles/base.py#L231).

### Validating DAG Update

Sometimes, it might be required to validate that DAGs got updated, for example, in case there is some issue with S3 connection. This might be especially actual for S3 DAG bundle, since for the syncing `_sync_to_local_dir_if_changed` method from `airflow.providers.amazon.aws.hooks.s3.S3Hook` class is used. For each file, this method compares local modification date and size with S3 modification date and size and based on this, the update happens. In case, time is desynchronized between worker and S3 and file was updated in a way that it's size did not change, there's a chance that file will not get updated. There are several potential ways to ensure DAGs are updated:

* Pod restarts. Upon pod restart, old DAG code disappears and DAG Bundle class downloads the latest DAG code during initialization. In case, if you are not worried about `_sync_to_local_dir_if_changed` method issue described above, it is enough to restart only DAG processor pods, since workers update DAG code each restart.
* Checksum calculation using custom DAG. The drawback of this approach is that it will only check that DAGs can be updated in general (and it will be checked only on the worker pod where the DAG was run). The checksum can be put in the XCOM -this way it will be accessible through airflow API.
* Checksum calculation using kubectl exec. With kubectl exec, it is possible to calculate checksum on any pod.

**Note**: As an example for checksum calculation in airflow dag-processor/worker containers for dag bundle with name `s3_dags`, it is possible to use the following command:

```bash
find /tmp/airflow/dag_bundles/s3_dags -type f -name "*.yaml" -or -name "*.py" -or -name "*.json" -or -name "*.csv" -or -name "*.zip" -or -name "*.sql" | sort -u | xargs cat | md5sum | cut -d ' ' -f 1
```

## Using Git Sync

**Note**: This approach is deprecated.

Airflow deployment can use GitSync image to download DAGs from Git. 

**Note**: When using gitSync, pay attention to `dags.gitSync.maxFailures` parameter. If connection to git is unstable, setting this parameter to low value can cause frequent gitSync sideCar restarts. 

### Using Community GitSync Approach

The Airflow community helm chart provides the possibility to deploy GitSync as init and sidecar containers. For more information, see [https://airflow.apache.org/docs/helm-chart/stable/manage-dags-files.html#using-git-sync](https://airflow.apache.org/docs/helm-chart/stable/manage-dags-files.html#using-git-sync). Since the Airflow platform uses the community Airflow chart with some changes, it is possible to use a community approach for using GitSync. For example:

```yaml
extraSecrets:
  git-credentials:
    stringData: |
      GIT_SYNC_USERNAME: 'legacy'
      GIT_SYNC_PASSWORD: 'legacy'
      GITSYNC_USERNAME: 'gituser'
      GITSYNC_PASSWORD: 'gitusertokenorpassword'
dags:
  gitSync:
    wait: 5
    subPath: tests_dags_image/dags
    repo: https://github.com/Netcracker/qubership-airflow.git
    branch: main
    credentialsSecret: git-credentials
    uid: null
    enabled: true
    maxFailures: 0
    securityContexts:
      container:
        capabilities:
          drop:
            - ALL
        allowPrivilegeEscalation: false
```

If you want to use gitSync with SSH with git, refer to the following example:

```yaml
sshSecret: |-
  -----BEGIN RSA PRIVATE KEY-----

  SSH key

  content

  goes

  here

  -----END RSA PRIVATE KEY-----
extraSecrets:
  airflow-ssh-secret:
    stringData: |
      gitSshKey: '{{ .Values.sshSecret }}'
dags:
  gitSync:
    wait: 5
    subPath: tests_dags_image/dags
    repo: git@github.com:Netcracker/qubership-airflow
    branch: main
    sshKeySecret: airflow-ssh-secret
    uid: null
    enabled: true
    maxFailures: 0
    securityContexts:
      container:
        capabilities:
          drop:
            - ALL
        allowPrivilegeEscalation: false
```

**Note**: For Airflow qubership releases 2.10.5.* and above, it is possible to pass the SSH key using `dags.gitSync.sshKey` parameter instead of using `extraSecrets`.

### Using GitSync With Custom Mount Path

**Note**: This approach is not recommended and is only supported for backward compatibility.

It is possible to mount DAGs received from GitSync to custom location with the `dags.mountPath` parameter. In this case, it is also necessary to manually set the `config.core.dags_folder` parameter to the desired folder and the `dags.persistence.subPath` parameter to the folder with dags within the GitSync volume (GitSync creates a symlink with the name `repo` where all the repository content is located). For example:

```yaml
...
extraSecrets:
  git-credentials:
    stringData: |
      GIT_SYNC_USERNAME: 'legacy'
      GIT_SYNC_PASSWORD: 'legacy'
      GITSYNC_USERNAME: 'gituser'
      GITSYNC_PASSWORD: 'gitusertokenorpassword'
...
dags:
  persistence:
    subPath: repo
  mountPath: /opt/airflow/dags/custom
  gitSync:
    repo: https://github.com/Netcracker/qubership-airflow.git
    branch: main
    credentialsSecret: git-credentials
    uid: null
    enabled: true
    maxFailures: 0
    securityContexts:
      container:
        capabilities:
          drop:
            - ALL
        allowPrivilegeEscalation: false
config:
  core:
    dags_folder: /opt/airflow/dags
```

## Using Rclone to Sync DAGs From Remote Storage

**Note**: This approach is deprecated.

The qubership platform repository includes an [Rclone](https://rclone.org/) docker image with a custom entrypoint that can be used to:

* synchronize the DAGs from remote cloud storages
* download the DAGs as a zip archive from a specific URL

The Rclone image approach works similarly to a community provided GitSync approach:

1. An Rclone init container is added to all scheduler and worker pods that downloads the DAGs from the remote storage and saves them to a volume that is used by Airflow containers as a DAG folder.
2. A sidecar container is added to all scheduler and worker pods that updates the DAGs from the remote storage in Airflow containers' DAGs volume.

As with GitSync, DAGs can be updated during the Airflow runtime.

Due to similarity, the Rclone synchronization approach uses the same configuration parameters as the GitSync approach, but the parameters have a bit different meaning. The GitSync parameters related to using Rclone instead of GitSync are described in the following table.

|Name|Description|
|---|---|
|dags.gitSync.enabled|Specifies if gitSync/Rclone is enabled.|
|dags.gitSync.rcloneImage|Specifies if rclone image should be used instead of gitSync(`false` by default).|
|images.rclone.image|Specifies the Rclone image. The default is the Rclone image of the chart release.|
|dags.gitSync.maxFailures|If set to `"FAIL_ON_ERROR"`, the Rclone container will fail if there is an error downloading the DAGs from a remote source. Otherwise, it will not fail and just log an error.|
|dags.gitSync.repo|Specifies if the DAGs should be copied from the cloud storage or from a remote zip file (must be set to `urlzip` in this case). |
|dags.gitSync.rev|Specifies the URL to download the zip archive with DAGs from the cloud storage or a folder within the cloud storage.|
|dags.gitSync.period|Specifies the time period between DAGs' updating.|

**Note**: It is possible to pass the `GITSYNC_VERBOSE` environment to Rclone in order to set the Rclone logging level. 

For example:

```yaml
dags:
  gitSync:
    ...
    rcloneImage: true
    ...
    enabled: true
    ...
    env:
      - name: "GITSYNC_VERBOSE"
        value: "DEBUG"
    ...
```

### Using TLS for Rclone Endpoint

It is possible to use custom TLS certificate to connect to endpoint using Rclone. A secret with a certificate must be created in Kubernetes first. You can do it using the `extraSecrets` parameter. Alternatively, the certificate
[can be requested from cert-manager](#getting-ca-certificate-from-cert-manager)(ca.crt in the secret). To mount the secret inside the pod, you can use `*.extraVolumes` and `gitSync.extraVolumeMounts` parameters. To specify the file with the certificate inside the pod, you can use `SSL_CERT_FILE` environment variable. For example, for certificate with name `defaultsslcertificate`:

```yaml
dagProcessor:
...
  extraVolumes:
...
    - name: defaultsslcertificate
      secret:
        secretName: defaultsslcertificate
...
workers:
  celery:
...
    extraVolumes:
...
      - name: defaultsslcertificate
        secret:
          secretName: defaultsslcertificate
...
dags:
  gitSync:
    env:
      - name: SSL_CERT_FILE
        value: "/ca-bundle.crt"
...
    extraVolumeMounts:
...
      - name: defaultsslcertificate
        mountPath: /ca-bundle.crt
        readOnly: true
        subPath: ca-bundle.crt
...
```

**Note:** When using the TLS enabled endpoint, it is possible to disable the certificate validation for Rclone by passing `RCLONE_NO_CHECK_CERTIFICATE` environment variable set to true, for example:
```yaml
...
dags:
  gitSync:
    env:
    - name: RCLONE_NO_CHECK_CERTIFICATE
      value: "true"
...
```

### Remote Cloud Storage

**Note**: Do not forget to add your DAGs as .py files to the cloud storage.

To synchronize the DAGs from the remote cloud storage, it is necessary to pass the remote cloud storage configuration with `[remotesrc]` config name as a secret to the Rclone container. 

It is also necessary to enable GitSync and set dags_folder to `/opt/airflow/dags`. For example, with minio config:

```yaml
...
dagProcessor:
...
  extraVolumes:
...
    - name: rclone-config
      secret:
        secretName: rclone-config
...
workers:
  celery:
...
    extraVolumes:
...
      - name: rclone-config
        secret:
          secretName: rclone-config
...
rcloneConfig: |-
  [remotesrc]

  type = s3

  provider = Minio

  env_auth = false

  access_key_id = minioaccesskey

  secret_access_key = miniosecretkey

  region = eu-central-1

  endpoint = http://minio.address.qubership.com:80

  location_constraint =

  server_side_encryption =
...
extraSecrets:
...
  'rclone-config':
    stringData: |
      rclone.conf: '{{.Values.rcloneConfig}}'
...
dags:
  gitSync:
...
    rcloneImage: true
    enabled: true
    rev: airflowdags
    securityContexts:
      container:
        capabilities:
          drop:
            - ALL
        allowPrivilegeEscalation: false
    extraVolumeMounts:
      - name: rclone-config
        mountPath: /config/rclone/rclone.conf
        readOnly: true
        subPath: rclone.conf
...
config:
...
  core:
...
    dags_folder: /opt/airflow/dags
...
```

### Using Downloadable ZIP Archive with DAGs

To download DAGs' ZIP archive from URL, it is necessary to set `dags.gitSync.repo` to `urlzip` and `dags.gitSync.rev` to the required URL. It is also necessary to set dags_folder to `/opt/airflow/dags`. 

For example:

```yaml
dags:
  gitSync:
    rcloneImage: true
    repo: urlzip
    rev: https://remote.http.server/dr_dag.zip
    uid: null
    enabled: true
    securityContexts:
      container:
        capabilities:
          drop:
            - ALL
        allowPrivilegeEscalation: false
...
config:
...  
  core:
...    
    dags_folder: /opt/airflow/dags
...
```

## Kerberos Support and HostAliases for Workers

**Note**: Kerberos support is only available for Kubernetes executor.

To enable Kerberos support the following parameters are required:
* `config.core.security`—This parameter must be set to `kerberos` to enable the Kerberos support in Airflow.
* `workers.celery.kerberosSidecar.enabled`—This parameter must be set to `true` to enable Kerberos sidecar in worker pods that updates Kerberos tickets.
* `kerberos.enabled`—This parameter must be set to `true` to enable Kerberos configurations.
* `kerberos.ccacheMountPath`—This parameter specifies the location of the ccache volume. By default it is set to `/var/kerberos-ccache`.
* `kerberos.ccacheFileName`—This parameter specifies the name of the ccache file. By default it is set to `ccache`.
* `kerberos.configPath`—This parameter specifies the path for the Kerberos configuration file. By default it is set to `/etc/krb5.conf`.
* `kerberos.keytabPath`—This parameter specifies the path for the Kerberos keytab file. By default it is set to `/etc/airflow.keytab`.
* `kerberos.principal`—This parameter specifies the name of the Kerberos principal. By default it is set to `airflow`.
* `kerberos.reinitFrequency`—This parameter specifies the frequency of reinitialization of the Kerberos token. By default is set to `3600`.
* `kerberos.config`—This parameters specifies the content of the configuration file for Kerberos. For more information, see [Airflow values.yaml](/charts/helm/airflow/values.yaml) for the default value.
* `kerberos.keytabBase64Content`—This parameter can be used to specify the keytab file content encoded in base64 format. If not specified, it is necessary to pre-create the secret in the namespace using the following command:
   `kubectl create secret generic {{ .Release.name }}-kerberos-keytab --from-file=kerberos.keytab`.
   Where,
    `{{ .Release.name }}` is `airflow-namespace_name` and the keytab file must be named `kerberos.keytab`.

The following is an example of Kerberos parameters:

```yaml
...
kerberos:
  enabled: true
  keytabBase64Content: BASE64ENCODEDKEYTAB
  ccacheMountPath: '/var/kerberos-ccache'
  ccacheFileName: 'cache'
  configPath: '/etc/krb5.conf'
  keytabPath: '/etc/airflow.keytab'
  principal: 'airflow-user@LDAP.REALM'
  reinitFrequency: 3600
  config: |
    # This is an example config showing how you can use templating and how "example" config
    # might look like. To make it production-ready you must replace it with your own configuration that
    # Matches your kerberos deployment. Administrators of your Kerberos instance should
    # provide the right configuration.
    [libdefaults]
    #renew_lifetime = 7d
    forwardable = true
    default_realm = TESTAD.LOCAL
    ticket_lifetime = 24h
    dns_lookup_realm = false
    dns_lookup_kdc = false
    default_ccache_name = /tmp/krb5cc_%{uid}
    #default_tgs_enctypes = aes des3-cbc-sha1 rc4 des-cbc-md5
    #default_tkt_enctypes = aes des3-cbc-sha1 rc4 des-cbc-md5
    [logging]
    default = FILE:/var/log/krb5kdc.log
    admin_server = FILE:/var/log/kadmind.log
    kdc = FILE:/var/log/krb5kdc.log
    [realms]
    TESTAD.LOCAL = {
    admin_server = DC.ldap.realm
    kdc = DC.ldap.realm
    }
    QUBERSHIP.COM = {
    }
    [domain_realm]
    ldap.realm = LDAP.REALM
    .ldap.realm = LDAP.REALM
...
workers:
  celery:
...
    kerberosSidecar:
      enabled: true
...
# if needed, add hostAliases:
    hostAliases:
      - ip: "10.118.32.211"
        hostnames:
        - "hadoop1.node.com"
      - ip: "10.118.32.212"
        hostnames:
        - "hadoop2.node.com"
...
config:
  core:
    security: 'kerberos'
...
```

**Note**: The Airflow service does not support an update from non-Kerberos installation to Kerberos and vice versa. If required, it is possible to reinstall Airflow service.

**Keytab File Generation**

The following is an example of keytab file generation in the environment where Kerberos is configured and `ktutil` command is available:

```
ktutil
ktutil: add_entry -password -p $AIRFLOW_USER -k 1 -e aes256-cts-hmac-sha1-96
ktutil: wkt $KEYTAB_FILENAME
ktutil: exit
```

Where,

* `$AIRFLOW_USER` - Airflow user to work with Kerberos.
* `$KEYTAB_FILENAME` - The name of keytab file that is created locally, `airflow.keytab`.

To get base64 keytab file content, you can use the `base64 $KEYTAB_FILENAME` command.

## LDAP Support for Web UI

**Note:** This section assumes that FAB auth manager is used. Airflow FAB provider is present in the image by default. To enable FAB auth manager in the config, it is necessary to set:

```yaml
config:
  core:
    auth_manager: airflow.providers.fab.auth_manager.fab_auth_manager.FabAuthManager
```

You can enable LDAP integration for Web UI using the installation parameters. For more information, refer to [https://airflow.apache.org/docs/apache-airflow/3.4.1/security/webserver.html](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/webserver.html), [https://flask-appbuilder.readthedocs.io/en/latest/security.html](https://flask-appbuilder.readthedocs.io/en/latest/security.html), and [https://flask-appbuilder.readthedocs.io/en/latest/config.html](https://flask-appbuilder.readthedocs.io/en/latest/config.html). The `webserver_config.py` can be specified using the `apiServer.apiServerConfig` parameter.

The following is an example for enabling LDAP without group mapping and with pre-created Admin user. 

```yaml
createUserJob:
...
  enabled: true
...
  defaultUser:
    role: Admin
    username: ldap_admin_username
...
apiServer:
...
  apiServerConfig: |
    import os
    from airflow.configuration import conf
    from flask_appbuilder.security.manager import AUTH_LDAP
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = conf.get('database', 'SQL_ALCHEMY_CONN')
    CSRF_ENABLED = True
    AUTH_TYPE = AUTH_LDAP
    AUTH_ROLE_ADMIN = 'Admin'
    AUTH_USER_REGISTRATION = True
    AUTH_USER_REGISTRATION_ROLE = 'Viewer'
    AUTH_LDAP_SERVER = 'ldap://openldap.qubership.com:18224'
    AUTH_LDAP_SEARCH = 'ou=users,ou=quber,dc=qubership,dc=com'
    AUTH_LDAP_BIND_USER = 'cn=Manager,dc=qubership,dc=com'
    AUTH_LDAP_BIND_PASSWORD = 'ldapbindpassword'
    AUTH_LDAP_UID_FIELD = 'cn'
    # LDAPS
    AUTH_LDAP_USE_TLS = False
...
```

In the example above, the `createUserJob.defaultUser.*` are required for providing `Admin` role to the `ldap_admin_username` user. This user must also be present in LDAP for successful login. 

The following is an example for enabling LDAP with group mapping:

```yaml
...
createUserJob:
  enabled: false
...
apiServer:
...
  apiServerConfig: |
    import os
    from airflow import configuration as conf
    from flask_appbuilder.security.manager import AUTH_LDAP
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = conf.get('database', 'SQL_ALCHEMY_CONN')
    CSRF_ENABLED = True
    AUTH_TYPE = 2
    AUTH_LDAP_SERVER = 'ldap://openldap.qubership.com:18224'
    AUTH_LDAP_SEARCH = 'ou=quberqa,dc=qubership,dc=com'
    AUTH_LDAP_BIND_USER = 'cn=Manager,dc=qubership,dc=com'
    AUTH_LDAP_BIND_PASSWORD = 'ldapbindpassword'
    AUTH_LDAP_UID_FIELD = 'cn'
    AUTH_LDAP_GROUP_FIELD = "memberOf"
    AUTH_USER_REGISTRATION = True
    AUTH_ROLES_SYNC_AT_LOGIN = True
    AUTH_ROLES_MAPPING = {
    "cn=my_test_group_1,ou=groups,ou=quberqa,dc=qubership,dc=com":
    ["Admin"],
    "cn=my_test_group_2,ou=groups,ou=quberqa,dc=qubership,dc=com":
    ["Viewer"]
    }
    # LDAPS
    AUTH_LDAP_USE_TLS = False
```

**Note**: If required, it is possible to store the `AUTH_LDAP_BIND_PASSWORD` in a secret created using the `extraSecrets` parameter. Load it into the pod using the `extraEnvFrom` parameter and use `os.getenv` in `apiServerConfig`. For example:

```yaml
extraSecrets:
   'ldap-bind-password':
     stringData: |
       AUTH_LDAP_BIND_PASSWORD: 'ldapbindpassword'
...
extraEnvFrom: |
  - secretRef:
      name: 'ldap-bind-password'
...
createUserJob:
  enabled: false
apiServer:
...
  apiServerConfig: |
    import os
    from airflow import configuration as conf
    from flask_appbuilder.security.manager import AUTH_LDAP
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = conf.get('database', 'SQL_ALCHEMY_CONN')
    CSRF_ENABLED = True
    AUTH_TYPE = 2
    AUTH_LDAP_SERVER = 'ldap://openldap.qubership.com:18224'
    AUTH_LDAP_SEARCH = 'ou=quberqa,dc=qubership,dc=com'
    AUTH_LDAP_BIND_USER = 'cn=Manager,dc=qubership,dc=com'
    AUTH_LDAP_BIND_PASSWORD = os.getenv('AUTH_LDAP_BIND_PASSWORD')
    AUTH_LDAP_UID_FIELD = 'cn'
    AUTH_LDAP_GROUP_FIELD = "memberOf"
    AUTH_USER_REGISTRATION = True
    AUTH_ROLES_SYNC_AT_LOGIN = True
    AUTH_ROLES_MAPPING = {
    "cn=my_test_group_1,ou=groups,ou=quberqa,dc=qubership,dc=com":
    ["Admin"],
    "cn=my_test_group_2,ou=groups,ou=quberqa,dc=qubership,dc=com":
    ["Viewer"]
    }
    # LDAPS
    AUTH_LDAP_USE_TLS = False
```

**Note**: Currently, the flower pod does not support LDAP integration.

## Keycloak User Interface Integration

Qubership platform supports 3 different possible ways to integrate airflow user interface with keycloak. As with LDAP, all these integrations can be enabled using installation parameters. The integrations are presented below.

**Note**: When running airflow behind a reverse proxy, like nginx-ingress, please also check https://airflow.apache.org/docs/apache-airflow/stable/howto/run-behind-proxy.html . Adding `--proxy-headers` flag and `FORWARDED_ALLOW_IPS` environment variable should be enough on most environments.

### Airflow FAB provider integration

**Note**: This section assumes that FAB auth manager is used. Airflow FAB provider is present in the image by default. To enable FAB auth manager in the config, it is necessary to set:

```yaml
config:
  core:
    auth_manager: airflow.providers.fab.auth_manager.fab_auth_manager.FabAuthManager
```

**Note**: FAB provider keyckoak integration does not support authentication for airflow API.

For more information, refer to [https://airflow.apache.org/docs/apache-airflow/3.4.1/security/](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/), [https://flask-appbuilder.readthedocs.io/en/latest/security.html](https://flask-appbuilder.readthedocs.io/en/latest/security.html), and [https://flask-appbuilder.readthedocs.io/en/latest/config.html](https://flask-appbuilder.readthedocs.io/en/latest/config.html). The `webserver_config.py` can be specified using the `apiServer.apiServerConfig` parameter. 

The qubership chart distribution includes a [webserver_config.py](/chart/helm/airflow/qs_files/webserver_config_keycloak.py) example file that can be used for the integration with keycloak IDP. This file requires keycloak IDP to support SCIM, but it can be modified to avoid SCIM reques.

This file can be loaded in the `apiServer.apiServerConfig` parameter, for example:

```yaml
createUserJob:
  enabled: false
apiServer:
  apiServerConfig: |-
    {{ .Files.Get "qs_files/webserver_config_keycloak.py" }}
...
```

For this file to work, a client must be created in Keycloak with a redirect URI set to the Airflow Web UI ingress.

Also, it is necessary to specify the following environment variables for Airflow pods:

* `KEYCLOAK_REALM_ID`- To specify the Keycloak realm ID that was created using the IDP cloud administrator panel.
* `CLIENT_ID`- Name of the UI client in Keycloak to use.
* `PRIVATE_GATEWAY_EXTERNAL_URL`- External URL for keycloak(ingress). For example, `https://ingress.keycloak.qubership.com`.
* `PRIVATE_GATEWAY_INTERNAL_URL`- Internal URL for keycloak(service). For example, `http://keycloak.keycloak-namespace.svc:8080`.
* `AIRFLOW_KEYCLOAK_ADMIN_ROLES`- A comma separated list of roles in Keycloak that is mapped to the Airflow admin role. If the user in Keycloak does not have this role, the users in Airflow will have a `viewer` role.
* `APP_URL_LOGOUT`- Optional variable. Can be used to specify where the user will be redirected after logout from airflow. By default, the user is redirected to the Airflow login page: the chart sets this variable to `https://<host>`, where `<host>` is the first host in `ingress.apiServer.hosts` or, if no ingress host is set, the first one in `apiServer.httpRoute.hostnames`.

### Airflow Keycloak Provider Integration

This integration uses [airflow keycloak provider](https://airflow.apache.org/docs/apache-airflow-providers-keycloak/stable/index.html) without any changes. This integration requires keycloak client to have keycloak OpenID Connect client to have authorization enabled and authorization resources/scopes/permissions configured. If there's access to keycloak admin credentials/client, it is possible to create resources/scopes/permissions using [airflow CLI](https://airflow.apache.org/docs/apache-airflow-providers-keycloak/stable/cli-refs.html). Alternatively, in case of no keycloak admin access, it is possible to configure the permissions on local test keycloak instance, export them and import on the required keycloak using user interface.

**Note**: If keycloak client does not have a secret, it is still necessary to set `client_secret` parameter, but it can be set to any string.

To specify keycloak auth manager, it is required to specify the following:

```yaml
config:
  core:
    auth_manager: airflow.providers.keycloak.auth_manager.keycloak_auth_manager.KeycloakAuthManager
...
createUserJob:
  enabled: false # Keycloak auth manager does not support custom users
```

Also, the following environment variables are required:

```yaml
  - name: AIRFLOW__KEYCLOAK_AUTH_MANAGER__CLIENT_ID
    value: KEYCLOAK_CLIENT
  - name: AIRFLOW__KEYCLOAK_AUTH_MANAGER__CLIENT_SECRET
    value: KEYCLOAK_CLIENT_SECRET
  - name: AIRFLOW__KEYCLOAK_AUTH_MANAGER__REALM
    value: KEYCLOAK_REALM
  - name: AIRFLOW__KEYCLOAK_AUTH_MANAGER__SERVER_URL
    value: http://keycloak-address/auth/
```

With this integration API is supported. It is possible to obtain API token with the following request:
```bash
$ curl -k -X 'POST' \
>     "https://airflow.ui.addrss.com/auth/token" \
>     -H 'Content-Type: application/json' \
>     -d '{
>     "username": "airflow_keycloak_user_name",
>     "password": "airflow_keycloak_password"
>     }'
```

### Custom QS Modified Airflow Keycloak Provider Integration

Qubership platform provides custom authManager that is based on KeycloakAuthManager from airflow keycloak provider. This auth manager provides permission based on keycloak role instead of resources configured in keycloak. If user role is among the ones specified as a comma-separated list in AIRFLOW_KEYCLOAK_ADMIN_ROLES environment variable, admin permissions will be granted. Otherwise, no permissions will be granted. In other ways, these authManager works exactly the same as KeycloakAuthManager from airflow keycloak provider, so the configuration options are also similar. To use Qubership platform custom authManager, it is necessary to specify the following:

```yaml
config:
  core:
    auth_manager: qskeycloakintegration.qs_keycloak_integration.QSRBACKeycloakAuthManager
```

Also, the following additional environment variable must be added:

```yaml
  - name: AIRFLOW_KEYCLOAK_ADMIN_ROLES
    value: airflow_test_role
```

**Note**: Airflow Keycloak authentication manager stores JWT with user information recieved from keycloak in cookies and some browsers have a limit on cookie size set to 4KB. Because of it in cases when received from keycloak user information is too large(for example, user has too many roles) authentication might not work and in browser console you will be able to see errors like `Set-Cookie header is ignored in response from url ... The combined size of the name and value must be then or equal to 4096 characters`. When this happens, it is recommended to reconfigure user on keycloak side (for example, to reduce the number of assigned roles).

### Keycloak With TLS

It is possible to use an https address for all keycloak integrations specified above. If the custom certificate (including the ones from cert-manager) or self-signed certificate are used, it is possible to mount these certificates into the pod and to set `REQUESTS_CA_BUNDLE` and `SSL_CERT_FILE` environment varibles to point to this file, for example:

```yaml
extraEnv: >-
  - name: REQUESTS_CA_BUNDLE
    value: /opt/airflow/mysslcert.crt
  - name: SSL_CERT_FILE
    value: /opt/airflow/mysslcert.crt
extraSecrets:
  mysslcert:
    stringData: >
      mysslcert.crt: -----BEGIN CERTIFICATE-----

                     certificate

...
                     content

                     goes here

                     -----END CERTIFICATE-----
apiServer:
  extraVolumeMounts:
    - name: mysslcert
      mountPath: /opt/airflow/mysslcert.crt
      subPath: mysslcert.crt
      readOnly: true
  extraVolumes:
    - name: mysslcert
      secret:
        secretName: mysslcert
```
If needed, as CA certificate it is possible to use pre-created secret with certificate, `defaultsslcertificate`(ca-bundle.crt in the secret) or [CA Certificate From Cert-Manager](#getting-ca-certificate-from-cert-manager)(ca.crt in the secret). 

## Enabling HTTPS for Airflow Ingresses

Some ingress providers allow setting default certificates and forcing HTTPS for all ingresses in a cluster. For example, refer to nginx ingress details at [https://kubernetes.github.io/ingress-nginx/user-guide/tls/#default-ssl-certificate](https://kubernetes.github.io/ingress-nginx/user-guide/tls/#default-ssl-certificate). In this case, all ingresses in the k8s cluster are using the same default certificate.

However, it is possible to use TLS for Airflow ingresses (API/flower) separately using a custom certificate. For example, for API server ingress:

```yaml
ingress:
  enabled: true
  apiServer:
    hosts:
      - name: web-airflow.kubernetes.qubership.com
        tls:
          enabled: true
          secretName: ingresscerts
```

In this example, `ingresscerts` is a name of the secret with certificates. It can be created manually before the installation. It also can be created during the installation using the `extraSecrets` parameter, for example:

```yaml
extraSecrets:
  'ingresscerts':
    type: kubernetes.io/tls
    stringData: |
      tls.crt: -----BEGIN CERTIFICATE-----

                certificate

                goes

...

                here

                -----END CERTIFICATE-----
      tls.key: -----BEGIN RSA PRIVATE KEY-----

                 RSA private key

                 goes
...

                 here

                 -----END RSA PRIVATE KEY-----
```

To use the default certificate of the ingress controller, leave `secretName` in `ingress.apiServer.hosts[].tls` empty.

### Using Cert-manager to Get Certificate for Ingress

**Note**: [cert-manager](https://cert-manager.io/) must be installed in the cluster for this to work. 

Cert-manager has support for providing https for ingresses by providing additional annotations. For more information, see [https://cert-manager.io/docs/usage/ingress/](https://cert-manager.io/docs/usage/ingress/). Airflow chart allows adding custom annotations for Airflow ingress and therefore uses cert-manager for securing Airflow ingress resources. For example:

```yaml
ingress:
  enabled: true
  apiServer:
    annotations:
      cert-manager.io/cluster-issuer: qa-issuer-self
    hosts:
      - name: web-airflow.kubernetes.qubership.com
        tls:
          enabled: true
          secretName: myingress-cert
```

## HTTPRoute for K8S Gateway API Support

Qubership platform provides an option to deploy HTTPRoute to expose airflow API server using K8S gateway API (as an alternative to ingress). For more information about k8s Gateway API and HTTPRoute, please refer to the _Official Kubernetes Documentation_ at https://gateway-api.sigs.k8s.io/ and https://gateway-api.sigs.k8s.io/guides/http-routing/ .

It is possible to deploy 3 objects: 
* Main HTTPRoute. It is required to replicate main ingress logic.
* Redirect HTTPRoute. It can be used for redirecting airflow user interface client from HTTP to HTTPS when using gateway with custom certificate.
* BackendTLSPolicy. It is required for verifying airflow certificate when TLS is enabled on airflow API server inside K8S.

The Qubership platform provides the `GATEWAY_SYSTEM_TYPE`, `GATEWAY_SYSTEM_NAME`, and `GATEWAY_SYSTEM_NAMESPACE` parameters, which describe the shared Gateway in the cluster. When `ingress.apiServer.enabled` and `apiServer.httpRoute.enabled` are `null` (the default), the chart derives them independently from `GATEWAY_SYSTEM_TYPE`:
* If `GATEWAY_SYSTEM_TYPE` contains `legacy-ingress`, the API server Ingress is created.
* If `GATEWAY_SYSTEM_TYPE` contains `gateway-api-default`, the API server HTTPRoute is created.
* If `GATEWAY_SYSTEM_TYPE` contains both values (for example, `"legacy-ingress, gateway-api-default"`), both the Ingress and the HTTPRoute are created.

Set `ingress.apiServer.enabled` or `apiServer.httpRoute.enabled` to `true` or `false` to override this logic regardless of `GATEWAY_SYSTEM_TYPE`. Setting both to `true` fails the deployment. The HTTPRoute also requires the Gateway API CRDs in the cluster. The deployment fails if they are missing.

Following configuration parameters are available:

|Name|Type|Default|Description|
|---|---|---|---|
|GATEWAY_SYSTEM_TYPE|`string`|`legacy-ingress`|Specifies whether to create the Ingress (`legacy-ingress`), the HTTPRoute (`gateway-api-default`), or both (`"legacy-ingress, gateway-api-default"`) when `ingress.apiServer.enabled` and `apiServer.httpRoute.enabled` are `null`|
|GATEWAY_SYSTEM_NAME|`string`|`default-external-gateway`|Name of the shared Gateway, used as the default `parentRefs[].name` for HTTPRoutes|
|GATEWAY_SYSTEM_NAMESPACE|`string`|`gateway-system`|Namespace of the shared Gateway, used as the default `parentRefs[].namespace` for HTTPRoutes|
|ingress.apiServer.enabled|`boolean`|`null`|Specifies if Ingress for API server is deployed. `null` derives the value from `GATEWAY_SYSTEM_TYPE`. Set to `true` or `false` to override.|
|apiServer.httpRoute.enabled|`boolean`|`null`|Specifies if HTTPRoute for API server is deployed. `null` derives the value from `GATEWAY_SYSTEM_TYPE`. Set to `true` or `false` to override.|
|apiServer.httpRoute.labels|`object`|`{}`|Extra labels for the HTTPRoute resource|
|apiServer.httpRoute.annotations|`object`|`{}`|Annotations for HTTPRoute and related objects|
|apiServer.httpRoute.parentRefs|`array`|see below|parentRefs for HTTPRoute (required when enabled, templated). Defaults to a single ref built from `GATEWAY_SYSTEM_NAME` and `GATEWAY_SYSTEM_NAMESPACE`.|
|apiServer.httpRoute.hostnames|`array`|`[]`|hostnames for HTTPRoute|
|apiServer.httpRoute.path|`string`|`"/"`|Default routing rule path (used when `rules` is empty)|
|apiServer.httpRoute.pathType|`string`|`PathPrefix`|Path type for the default rule: `PathPrefix`, `Exact`, or `RegularExpression`|
|apiServer.httpRoute.rules|`array`|`[]`|Custom routing rules. When set, overrides the default rule from `path`+`pathType`.|
|apiServer.httpRoute.redirectRoute.enabled|`boolean`|`false`|Specifies if redirect HTTPRoute for API server is deployed|
|apiServer.httpRoute.redirectRoute.parentRefs|`array`|see below|parentRefs for redirect HTTPRoute (templated). Defaults to a single ref built from `GATEWAY_SYSTEM_NAME` and `GATEWAY_SYSTEM_NAMESPACE` that targets port `80`.|
|apiServer.httpRoute.backendTLSPolicy.enabled|`boolean`|`false`|Specifies if backendTLSPolicy should be deployed|
|apiServer.httpRoute.backendTLSPolicy.hostname|`string`|`''`|Hostname for backendTLSPolicy|
|apiServer.httpRoute.backendTLSPolicy.caCertificateRefs|`array`|`[]`|caCertificateRefs for backendTLSPolicy|
|apiServer.httpRoute.backendTLSPolicy.wellKnownCACertificates|`string`|`""`|wellKnownCACertificates for backendTLSPolicy|
|apiServer.httpRoute.backendTLSPolicy.subjectAltNames|`array`|`[]`|subjectAltNames for backendTLSPolicy|

Default `apiServer.httpRoute.parentRefs`:
```yaml
apiServer:
  httpRoute:
    parentRefs:
      - group: gateway.networking.k8s.io
        kind: Gateway
        name: "{{ .Values.GATEWAY_SYSTEM_NAME }}"
        namespace: "{{ .Values.GATEWAY_SYSTEM_NAMESPACE }}"
        # Uncomment when redirectRoute is enabled, so this route targets only the HTTPS listener.
        # port: 443
```

Default `apiServer.httpRoute.redirectRoute.parentRefs`:
```yaml
apiServer:
  httpRoute:
    redirectRoute:
      parentRefs:
        - group: gateway.networking.k8s.io
          kind: Gateway
          name: "{{ .Values.GATEWAY_SYSTEM_NAME }}"
          namespace: "{{ .Values.GATEWAY_SYSTEM_NAMESPACE }}"
          port: 80
```

Configuration example with explicit settings that override the defaults can be found below:
```yaml
apiServer:
  httpRoute:
    enabled: true
    parentRefs:
      - group: gateway.networking.k8s.io
        kind: Gateway
        name: default-external-gateway
        namespace: envoy-api-gateway
    hostnames:
      - airflow-gateway.your.k8s.hostname
```

## Enabling HPAs for workers and API server

It is possible to configure HPAs for workers and API servers using `apiServer.hpa.*` and `workers.celery.hpa.*` parameters, for example:

```yaml
workers:
  celery:
    hpa:
      behavior:
        scaleUp:
          stabilizationWindowSeconds: 600
          policies:
            - type: Percent
              value: 100
              periodSeconds: 15
            - type: Pods
              value: 1
              periodSeconds: 15
          selectPolicy: Max
      enabled: true
      minReplicaCount: 1
      maxReplicaCount: 3
      metrics:
        - type: Resource
          resource:
            name: cpu
            target:
              type: Utilization
              averageUtilization: 50
```

For more information, please refer to the _Kubernetes Official Documentation_ at [https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) .

## Prometheus Monitoring and Alerts

This section provides details about Prometheus monitoring and alerts.

### Plugin Prometheus Monitoring

The platform image contains the airflow-exporter plugin that exposes Prometheus metrics in the Web UI pod at the `/admin/metrics` endpoint. For more information about airflow-exporter, refer to [https://github.com/epoch8/airflow-exporter](https://github.com/epoch8/airflow-exporter). It allows using Grafana Dashboard and Prometheus alerts. 

**Note**: It requires Prometheus Operator with sufficient permissions installed in the cluster.

To enable service monitor that gathers Prometheus metrics, you must specify the following in the installation parameters:

```yaml
serviceMonitor:
  enabled: true
  interval: "30s"
```

**Note**: It is also possible to specify [Prometheus `scrapeTimeout`](https://github.com/prometheus-operator/prometheus-operator/blob/main/Documentation/api.md#endpoint), for example:

```yaml
serviceMonitor:
  enabled: true
  interval: "180s"
  scrapeTimeout: "150s"
```

However, you should avoid long Prometheus scrapes, as it is better to increase the Web UI and Postgres resources.

### StatsD Prometheus Exporter Monitoring

The chart also allows to use [official airflow metrics](https://airflow.apache.org/docs/apache-airflow/3.4.1/logging-monitoring/metrics.html) with [statsd_exporter](https://github.com/prometheus/statsd_exporter). To enable StatsD exporter and service monitor that gathers Prometheus metrics from the StatsD exporter, you must specify the following in the installation parameters:

```yaml
statsd:
  enabled: true
...
serviceMonitorStatsd:
  enabled: true
```

**Note**: It is possible to change the logging level of the statsd pod by adding `--log.level=debug` to statsd arguments. For example:

```yaml
statsd:
...
  args: ["--statsd.mapping-config=/etc/statsd-exporter/mappings.yml", "--log.level=debug"]
...
```

### Grafana Dashboard

Qubership platform Grafana Dashboard is installed when the `platformAirflowMonitoring` parameter is set to `true`:
 
```yaml
platformAirflowMonitoring: true
```

The dashboard has panels that use airflow-exporter plugin and that use StatsD Prometheus exporter metrics. For more information about dashboard, refer to _[Cloud Platform Monitoring Guide](/docs/public/monitoring.md)_.

### Prometheus Alerts

To enable Prometheus alerts, you must specify the following in the installation parameters:

```yaml
prometheusRule:
  enabled: true
  additionalLabels:
    app.kubernetes.io/component: monitoring
```

To enable Kubernetes alerts, based on Kubernetes metrics, you must set the `prometheusRule.kubeAlerts` parameter to `true`. For example:

```yaml
prometheusRule:
  enabled: true
  kubeAlerts: true
  additionalLabels:
    app.kubernetes.io/component: monitoring
```

It is also possible to enable the alerts for failed DAGs/tasks or long running DAGs. For example,

```yaml
platformAirflowMonitoring: true
serviceMonitor:
  enabled: true
  selector:
    app.kubernetes.io/component: monitoring
  path: /admin/metrics
  interval: "30s"
prometheusRule:
  additionalLabels:
    app.kubernetes.io/component: monitoring
  enabled: true
  dagAlerts:
    enabled: true
    taskFailed: true
    maxDagRunDuration: 3600
```

For more information about alerts, refer to _[Cloud Platform Monitoring Guide](/docs/public/monitoring.md)_.

You can also specify custom alerts. For example, you can specify the alert for log leaning dag running too long:

```yaml
prometheusRule:
  enabled: true
  kubeAlerts: true
  additionalLabels:
    app.kubernetes.io/component: monitoring
  groups: [
  {
    "name": "general.rules",
    "rules": [
      {
        "alert": "Cleaner dag is stuck",
        "annotations": {
          "description": "Cleaner dag is stuck",
          "summary": "Cleaner dag is stuck"
        },
        "expr": "max(airflow_dag_run_duration{namespace=\"airflow2\", dag_id=\"airflow-pod-log-cleanup\"}) > 3600",
        "for": "1m",
        "labels": {
          "severity": "High",
          "namespace": "airflow",
          "service": "airflow"
        }
      }
    ]
  }
]
```

## Status Provisioner Job

**Note**: To disable the job, set `statusProvisioner.enabled` to "false".

Status Provisioner is a component for providing the overall service status.

|Name|Description|
|---|---|
|statusProvisioner.enabled|Specifies if the status provisioner job is deployed.|
|statusProvisioner.dockerImage|The image for the Deployment Status Provisioner pod.|
|statusProvisioner.lifetimeAfterCompletion|The number of seconds that the job remains alive after its completion.|
|statusProvisioner.podReadinessTimeout|The timeout in seconds that the job waits for the monitored resources to be ready or completed.|
|statusProvisioner.integrationTestsTimeout|The timeout in seconds that the job waits for the integration tests to complete.|
|statusProvisioner.labels|Labels to add to Status Provisioner objects.|
|statusProvisioner.securityContext|The pod-level security attributes and common container settings for the Status Provisioner pod.|
|statusProvisioner.resources|The pod resource requests and limits.|
|statusProvisioner.priorityClassName|Specifies the priority class name for Status Provisioner.|

```yaml
 statusProvisioner:
   enabled: true
   dockerImage: ghcr.io/netcracker/qubership-deployment-status-provisioner:main
   lifetimeAfterCompletion: 600
   podReadinessTimeout: 300
   integrationTestsTimeout: 300
   labels: {}
   securityContexts:
     pod: {}
     container: {}
   resources: {}
 ```

**Note**: In case of installation in the DR schema, the Status Provisioner skips status checking for components that have replicas set to 0.

## Trino Connection Integration

Airflow integration tests can verify Trino SQL connections by executing the `sql_trino_variable_catalog` DAG. This DAG exercises Trino functionality, including catalog creation, schema management, and data verification.

### Configuring Trino Integration Tests

To enable Trino connection testing, set the Trino connection parameters in the integration‑tests configuration. Once configured, the test runner will:

1. Create an HTTP connection to the Trino server.  
2. Store the catalog configuration as an Airflow variable.  
3. Unpause and trigger the `sql_trino_variable_catalog` DAG.  
4. Wait for the DAG execution to finish.

**DAG execution flow**

- Create a test catalog using the specified connector.  
- Create a schema inside the catalog.  
- Create a test table and populate it with sample data.  
- Verify that the row count matches the expected value.  
- Confirm that the table’s data content is correct.  
- Clean up all resources that were created (table, schema, and catalog).

**Note**: If Trino credentials are absent from the integration‑test secrets, the Trino test will be skipped automatically.

### Using Trino Tests via Airflow UI

To manually run the Trino test DAG via the Airflow UI:

1. Navigate to the Airflow Web UI
2. Locate the `sql_trino_variable_catalog` DAG in the DAGs list
3. Ensure the Trino connection named `trino_default` is created with proper credentials
4. Set the `trino_catalog_config` Airflow variable with the desired catalog configuration
5. Unpause the DAG
6. Trigger a DAG run
7. Monitor the task execution in the graph view

Example `trino_catalog_config` variable value (as JSON):

```json
{
  "catalog_name": "test_catalog",
  "connector_type": "iceberg",
  "schema_name": "test_schema",
  "table_name": "test_table",
  "catalog_properties": {
    "connector.name": "iceberg",
    "warehouse.location": "s3://my-warehouse"
  }
}
```

## Integration Tests

|Name|Description|
|---|---|
|integrationTests.enabled|Specifies if the integration tests' components are deployed.|
|integrationTests.service.name|Specifies the name of Airflow integration tests' service.|
|integrationTests.secret.airflow.user|Specifies the user for authentication in Airflow.|
|integrationTests.secret.airflow.password|Specifies the password for authentication in Airflow.|
|integrationTests.secret.dbaas.user|Specifies the user for authentication in DBaaS. Only used when `dbaasM2mEnabled` is `false`.|
|integrationTests.secret.dbaas.password|Specifies the password for authentication in DBaaS. Only used when `dbaasM2mEnabled` is `false`.|
|integrationTests.secret.trino.host|Specifies the Trino server host name or IP address.|
|integrationTests.secret.trino.port|Specifies the Trino server port number.|
|integrationTests.secret.trino.user|Specifies the user for authentication in Trino.|
|integrationTests.secret.trino.password|Specifies the password for authentication in Trino. Dont add if the connection to trino is insecure |
|integrationTests.secret.trino.catalog_config|Specifies the Trino catalog configuration as a JSON object with the following structure: `catalog_name`, `connector_type`, `schema_name`, `table_name`, and `catalog_properties`.|
|integrationTests.serviceAccount.create|Specifies whether the service account for Airflow integration tests is to be deployed or not.|
|integrationTests.serviceAccount.name|Specifies the name of the service account that is used to deploy Airflow integration tests.|
|integrationTests.dbaasM2mEnabled|Enables M2M authentication for DBaaS requests using a Kubernetes projected service account token. When enabled, `secret.dbaas.user` and `secret.dbaas.password` are ignored.|
|integrationTests.maasM2mEnabled|Enables M2M authentication for MaaS requests using a Kubernetes projected service account token.|
|integrationTests.image|Specifies the Docker image of Airflow integration tests.|
|integrationTests.tags|Specifies the tags combined together with `AND`, `OR`, and `NOT` operators that select test cases to run.|
|integrationTests.airflowHost|Specifies the host name of the Airflow API server.|
|integrationTests.airflowPort|Specifies the port of Airflow.|
|integrationTests.workerServiceName|Specifies the name of the Airflow Worker service.|
|integrationTests.apiServiceName|Specifies the name of the Airflow API service.|
|integrationTests.schedulerDeployment|Specifies the name of the Airflow Scheduler deployment.|
|integrationTests.dagProcessorDeployment|Specifies the name of the DAG Processor deployment.|
|integrationTests.prometheusHost|Specifies the host name of the Prometheus service.|
|integrationTests.prometheusPort|Specifies the port of the Prometheus service.|
|integrationTests.executorType|Specifies the type of worker executor. The possible value is `CeleryExecutor` or `KubernetesExecutor`.|
|integrationTests.securityContexts|Specifies the pod and container security contexts for the Airflow integration tests' pod.|
|integrationTests.statusWritingEnabled|Specifies the writing status of integration tests' execution to the specified Custom Resource.|
|integrationTests.isShortStatusMessage|Specifies whether to use a short status message format.|
|integrationTests.onlyIntegrationTests|Specifies if only integration tests should be run, not affecting deploy status.|
|integrationTests.resources|Specifies the resource requests and limits for the integration tests' container.|
|integrationTests.priorityClassName|Specifies the priority class name for integration tests.|

```yaml
integrationTests:
  enabled: false
  service:
    name: airflow-integration-tests
  secret:
    airflow:
      user: "admin"
      password: "admin"
    dbaas:
      user: ""
      password: ""
    trino:
      host: ""
      port: ""
      user: ""
      password: ""
      catalog_config: {}
  serviceAccount:
    create: true
    name: "airflow-integration-tests"
  dbaasM2mEnabled: true
  maasM2mEnabled: true
  image: "ghcr.io/netcracker/qubership-airflow-integration-tests:main"
  tags: "smoke"
  airflowHost: "airflow-api-server"
  airflowPort: 8080
  workerServiceName: "airflow-worker"
  apiServiceName: "airflow-api-server"
  schedulerDeployment: "airflow-scheduler"
  dagProcessorDeployment: "airflow-dag-processor"
  prometheusHost: ""
  prometheusPort: 9090
  executorType: "CeleryExecutor"
  statusWritingEnabled: "true"
  isShortStatusMessage: "true"
  onlyIntegrationTests: "false"
  securityContexts:
    pod:
      runAsUser: 50000
      runAsNonRoot: true
      runAsGroup: 50000
      fsGroup: 50000
      seccompProfile:
        type: RuntimeDefault
    container:
      capabilities:
        drop:
          - ALL
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
  resources: {}
```

### Tags Description

This section contains information about integration test tags that can be used to test the Airflow service. You can use the following tags:

* `airflow` tag runs all tests connected to the Airflow service.
    * `smoke` tag runs all tests connected to the smoke scenarios like `Check Status API`, `Run Dag To Check PG Connection`, `Run Dag To Check Trino Connection`, and `Run noop_dag` tests.
      * `pg_connection_dag` tag runs `Run Dag To Check PG Connection` test.
      * `trino_connection_dag` tag runs `Run Dag To Check Trino Connection` test.
    * `ha` tag runs all tests connected to the HA scenarios.
      * `worker` tag runs `Test HA Case With Worker Pods Sleep Dag` and `Test HA Case With Worker Pods Sleep Dag With Retries` tests.
      * `scheduler` tag runs `Test HA Case With Scheduler Pod Sleep Dag With Retries` test.
      * `api` tag runs `Test HA Case With API pod` test.
    * `alert` tag runs all tests connected to Monitoring scenarios.
      * `worker_degraded` tag runs `Test Alert Worker Statefulset/Deployment Is Degraded` test.
      * `worker_down` tag runs `Test Alert Worker Error` test.
      * `worker_down_firing` tag runs `Test Alert Worker Error With Firing State` test.
      * `scheduler_down` tag runs `Test Alert Scheduler error` test.
      * `api_down` tag runs `Test Alert API error` test.
    * `airflow_images` tag runs all tests connected to check pod images' scenarios.
      * `airflow_images_worker` tag runs `Test Hardcoded Images In Worker` test.
      * `airflow_images_scheduler` tag runs `Test Hardcoded Images In Scheduler` test.
      * `airflow_images_apiserver` tag runs `Test Hardcoded Images In Apiserver` test.
      * `airflow_images_tests` tag runs `Test Hardcoded Images In Tests` test.
      * `airflow_images_statsd` tag runs `Test Hardcoded Images In Statsd` test.
    
**Note**: In case of running tests with the `airflow` tag, increase the timeouts for the status provisioner `statusProvisioner.integrationTestsTimeout: 3000`.

**Note**: For proper work of all integration tests, the following dags should be present in Airflow: `noop_dag`, `sleeping_dag`, `sleep_dag_with_retries`, `postgres_operator_test_dag`, and `sql_trino_variable_catalog` (if Trino testing is enabled).
    
# Installation

For more information about Helm parameters, refer to the _Official Airflow Helm Repository_ at [https://github.com/apache/airflow/tree/main/chart](https://github.com/apache/airflow/tree/main/chart).


**Note**: When deploying with ArgoCD or ArgoCD based tools, it is necessary to add `"argocd.argoproj.io/hook": "Sync"`, 
`"argocd.argoproj.io/hook-delete-policy": "HookSucceeded"` annotations to the Airflow Migrate Database Job, and `"argocd.argoproj.io/hook": "PostSync"`, 
`"argocd.argoproj.io/hook-delete-policy": "HookSucceeded"` annotations to the Airflow Create User Job. It is possible to do using `.Values.createUserJob.jobAnnotations` and `.Values.migrateDatabaseJob.jobAnnotations` parameters. Also, it might be necessary to set the `useHelmHooks` parameter to `false`, for example:

```yaml
...
  migrateDatabaseJob:
    useHelmHooks: false
    jobAnnotations:
      argocd.argoproj.io/hook: "Sync"
      argocd.argoproj.io/hook-delete-policy: "HookSucceeded"
...
  createUserJob:
    jobAnnotations:
      argocd.argoproj.io/hook: "PostSync"
      argocd.argoproj.io/hook-delete-policy: "HookSucceeded"
...
```

**Note**: Unless the `config.core.dags_are_paused_at_creation` parameter is set to `false` or the DAGs are specifically created with the `is_paused_upon_creation` parameter, Airflow DAGs are disabled by default and must be enabled manually in the Web UI if required. For more information, refer to [https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#dags-are-paused-at-creation](https://airflow.apache.org/docs/apache-airflow/stable/configurations-ref.html#dags-are-paused-at-creation) and [https://airflow.apache.org/docs/apache-airflow/stable/_api/airflow/models/dag/index.html#module-airflow.models.dag](https://airflow.apache.org/docs/apache-airflow/stable/_api/airflow/models/dag/index.html#module-airflow.models.dag).

## On-Prem

The information for On-Prem is specified below.

### HA Scheme

For HA scheme, it is necessary to have more than one scheduler and worker (for Celery executor). If Web UI is important in your case, it is possible to have more than one Web UI too. 
The parameters responsible for it are:
`scheduler.replicas`, `workers.celery.replicas`, `dagProcessor.replicas` and `apiServer.replicas`.

For providing high availability in case of accessing task logs, refer to the [Airflow Logging Config Classes](#airflow-logging-config-classes) section.

### DR Scheme

For DR scheme, refer to the [Airflow Site Manager and DR Deployment](#airflow-site-manager-and-dr-deployment) section.

### Non-HA Scheme

For the non-HA scheme, it is possible to set each component number to one. In case of accessing logs, it is possible to write the task logs only to stdout.

## AWS

In AWS Kubernetes, Airflow can be installed similar to common Kubernetes. SSL ElasticCache is supported, and Redis connection in this case can be specified as follows:

```yaml
...
data:
...
  brokerUrl: redis://airflowredis.your.elasticcache.address
...
```

You can also refer to Amazon MWAA in AWS at [https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html](https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html).

**Note**: For more extensive configuration and easier troubleshooting, it is recommended to use the Qubership Platform Airflow with Qubership Platform Redis.

## Manual Helm Installation

For the Airflow installation, preinstall Helm 3 referring to [https://github.com/helm/helm/releases/tag/v3.0.0](https://github.com/helm/helm/releases/tag/v3.0.0). Download the helm chart from the [chart/helm/airflow](/chart/helm/airflow) folder and configure the [values.yaml](/chart/helm/airflow/values.yaml) file. 

After you configure the [values.yaml](/chart/helm/airflow/values.yaml) file parameters, you can deploy Airflow using the following command:

```
$ helm install airflow <path_to_helm_chart_folder> --namespace <airflow_namespace> --kubeconfig <path_to_kubeconfig> 
```

**Note**: The images for the **values.yaml** file can been found in packages or on release page.

# Upgrade

Airflow supports the helm update. Therefore, the app and deployer jobs also support the update and the process is similar to installation. Note that `data.brokerUrl` and `fernetKey` cannot be changed during the upgrade.

**Note**: In the custom image, it is also necessary to update the DAGs and ensure that the required providers are installed. For more information, refer to the _Official Airflow Documentation_ at [https://airflow.apache.org/docs/apache-airflow/stable/upgrading-to-2.html#step-5-upgrade-airflow-dags](https://airflow.apache.org/docs/apache-airflow/stable/upgrading-to-2.html#step-5-upgrade-airflow-dags) and [https://airflow.apache.org/docs/apache-airflow-providers/#community-maintained-providers](https://airflow.apache.org/docs/apache-airflow-providers/#community-maintained-providers).

**Note**: If a new Airflow version modifies the PG Airflow database, it is not possible to rollback from the new Airflow version (unless you have a PG backup with the previous version).
