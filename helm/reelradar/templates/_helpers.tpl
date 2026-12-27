{{/*
Return the application name.
*/}}
{{- define "reelradar.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Return the release-specific resource name.
*/}}
{{- define "reelradar.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "reelradar.name" .) | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common application labels.
*/}}
{{- define "reelradar.labels" -}}
app.kubernetes.io/name: {{ include "reelradar.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
environment: {{ .Values.global.environment | quote }}
{{- end }}