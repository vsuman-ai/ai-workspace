{{/*
Common labels
*/}}
{{- define "ai-inference-stack.labels" -}}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Sentiment selector labels
*/}}
{{- define "ai-inference-stack.sentiment.selectorLabels" -}}
app.kubernetes.io/name: {{ index .Values "sentiment-classification" "name" }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Triton selector labels
*/}}
{{- define "ai-inference-stack.triton.selectorLabels" -}}
app.kubernetes.io/name: {{ .Values.triton.name }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
