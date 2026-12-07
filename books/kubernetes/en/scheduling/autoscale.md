# `kubectl autoscale`: add Pods as the load grows

Access is heavy in the daytime and light at night. If you fix the number of Pods for the peak, the night is wasted. If you size it for the average, the peak is not covered. A HorizontalPodAutoscaler (HPA) measures the CPU utilization of Pods and increases or decreases the number of Pods automatically.

## `kubectl top`: see usage

An HPA receives usage data from metrics-server. k3s installs metrics-server from the start. You can see the values that metrics-server measured with `kubectl top`.

```console
$ kubectl top nodes
NAME    CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
node1   253m         3%       834Mi           5%
$ kubectl top pods --namespace kube-system
NAME                                      CPU(cores)   MEMORY(bytes)
coredns-577d995dff-88n5h                  3m           14Mi
local-path-provisioner-56c6584955-t8ck5   1m           9Mi
metrics-server-778c4649b4-6zdkj           6m           21Mi
svclb-traefik-0468dc76-4vt8n              0m           0Mi
traefik-68df944ff7-lkx5q                  1m           24Mi
```

The `m` for CPU is a thousandth of a core (`250m` is 0.25 cores), and `Mi` for memory is a unit in powers of two, where Mi is 1024 × 1024 bytes.

## `kubectl autoscale`: create an HPA

An HPA calculates utilization as a fraction of the Pod's `requests`. So the target Pods must have `requests` written. Create a Deployment to be the HPA's target. It requests `cpu: 20m` for its nginx Pods.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          resources:
            requests:
              cpu: 20m
            limits:
              cpu: 100m
```

Do not write `replicas`. The HPA decides the number, so if you write it, the number the HPA decided is overwritten at every `kubectl apply` ([How fields you did not write are handled](../manifest/apply.md)).

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl autoscale deployment web --cpu=50% --min=1 --max=4
horizontalpodautoscaler.autoscaling/web autoscaled
$ kubectl get hpa web
NAME   REFERENCE        TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
web    Deployment/web   cpu: 25%/50%   1         4         1          30s
```

`--cpu=50%` is a target: keep the Pods' average CPU utilization at 50% of `requests`. `--min` and `--max` are the lower and upper limits on the number of Pods. `cpu: current utilization/target` in `TARGETS` shows the current value and the target side by side. Right after creation, and until metrics-server has measured, it shows `<unknown>`.

## Putting load on it and watching it grow

Run two Pods that keep sending requests to `web`, to put load on it.

```console
$ kubectl create deployment load --image=busybox:1.37 --replicas=2 -- sh -c 'while true; do wget -q -O- http://web > /dev/null; done'
deployment.apps/load created
$ kubectl get hpa web -w
NAME   REFERENCE        TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
web    Deployment/web   cpu: 25%/50%   1         4         1          30s
web    Deployment/web   cpu: 0%/50%    1         4         1          45s
web    Deployment/web   cpu: 460%/50%   1         4         1          60s
web    Deployment/web   cpu: 500%/50%   1         4         4          75s
web    Deployment/web   cpu: 220%/50%   1         4         4          90s
```

The utilization greatly exceeded the 50% target, so the HPA increased the number of Pods. `REPLICAS` reached 4, the `--max`. As Pods increase, the average utilization falls.

```console
$ kubectl get pods -l app=web
NAME                   READY   STATUS    RESTARTS   AGE
web-7cc58d5bc8-frbcg   1/1     Running   0          45s
web-7cc58d5bc8-h82pf   1/1     Running   0          45s
web-7cc58d5bc8-lrvkv   1/1     Running   0          45s
web-7cc58d5bc8-thsh8   1/1     Running   0          106s
$ kubectl top pods
NAME                    CPU(cores)   MEMORY(bytes)
load-75689bcdf5-nzdt9   914m         7Mi
load-75689bcdf5-zv64q   889m         7Mi
web-7cc58d5bc8-frbcg    26m          8Mi
web-7cc58d5bc8-h82pf    35m          8Mi
web-7cc58d5bc8-lrvkv    34m          8Mi
web-7cc58d5bc8-thsh8    25m          10Mi
```

The number of Pods that the HPA decides is roughly "current number × current utilization ÷ target", rounded up. With one Pod and a utilization of 400%, eight times the 50% target, the calculation says that 1 × 400 ÷ 50 = 8 Pods are needed, but it stops at the `--max` of 4.

## Scaling down is slow

Even when the load drops, the number of Pods does not fall right away. The HPA reduces the number of Pods using the highest of the recommended values over a recent period. The default for this period is 300 seconds (5 minutes), and you can change it with `spec.behavior.scaleDown.stabilizationWindowSeconds`. This keeps the number of Pods from going up and down with brief swings in load.

```console
$ kubectl explain horizontalpodautoscaler.spec.behavior.scaleDown.stabilizationWindowSeconds | sed -n '/^DESCRIPTION/,$p'
DESCRIPTION:
    stabilizationWindowSeconds is the number of seconds for which past
    recommendations should be considered while scaling up or scaling down.
    StabilizationWindowSeconds must be greater than or equal to zero and less
    than or equal to 3600 (one hour). If not set, use the default values: - For
    scale up: 0 (i.e. no stabilization is done). - For scale down: 300 (i.e. the
    stabilization window is 300 seconds long).
```

To delete the HPA, run `kubectl delete hpa web`. The Deployment's Pods stay at the number they have at that time.
