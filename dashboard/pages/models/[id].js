import React, { useState } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { ArrowLeft, RefreshCw } from 'lucide-react';
import { toast } from 'react-hot-toast';
import Layout from '../../components/Layout';
import AuditLog from '../../components/AuditLog';
import ConfirmModal from '../../components/ConfirmModal';
import DriftChart from '../../components/DriftChart';
import ModelVersions from '../../components/ModelVersions';
import RetrainingHistory from '../../components/RetrainingHistory';
import StatusBadge from '../../components/StatusBadge';
import WebhookConfig from '../../components/WebhookConfig';
import { withAuth } from '../../hooks/useAuth';
import { useDrift } from '../../hooks/useDrift';
import { rollbackModel } from '../../lib/api';
import { formatDate, formatPercent } from '../../lib/utils';

function ModelDetails() {
  const router = useRouter();
  const modelId = typeof router.query.id === 'string' ? router.query.id : undefined;
  const {
    model,
    driftData,
    retrainHistory,
    auditLog,
    versions,
    loading,
    error,
    lastUpdated,
    refresh
  } = useDrift(modelId);
  const [targetVersion, setTargetVersion] = useState(null);
  const [confirmRollback, setConfirmRollback] = useState(false);
  const [rollingBack, setRollingBack] = useState(false);

  const requestRollback = (version) => {
    setTargetVersion(version);
    setConfirmRollback(true);
  };

  const handleRollback = async () => {
    if (!modelId || !targetVersion) {
      return;
    }

    setRollingBack(true);
    try {
      await rollbackModel(modelId, targetVersion);
      toast.success('Model rolled back successfully.');
      setConfirmRollback(false);
      setTargetVersion(null);
      await refresh();
    } catch (rollbackError) {
      toast.error(rollbackError.message || 'Failed to roll back model.');
    } finally {
      setRollingBack(false);
    }
  };

  if (loading && !model) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <div className="w-8 h-8 border-4 border-[#24b47e] border-t-transparent rounded-full animate-spin" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout
      error={error}
      onRefresh={refresh}
      lastUpdated={lastUpdated}
      isRefreshing={loading}
    >
      <Head>
        <title>{model ? `${model.model_id} - DriftGuard` : 'Model Details - DriftGuard'}</title>
      </Head>

      <div className="space-y-6">
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 text-sm text-[#a1a1aa] hover:text-[#ededed] transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to fleet
        </Link>

        {model ? (
          <>
            <section className="bg-[#121214] border border-white/10 rounded-xl p-5 md:p-6">
              <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                <div className="min-w-0">
                  <p className="text-xs uppercase tracking-wider text-[#a1a1aa] mb-2">Model details</p>
                  <h1 className="text-xl md:text-2xl font-bold text-[#ededed] break-all">{model.model_id}</h1>
                  <p className="text-xs text-[#a1a1aa] mt-2">
                    Registered {formatDate(model.created_at)}
                  </p>
                </div>
                <StatusBadge status={model.status || 'unknown'} />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6 pt-5 border-t border-white/10">
                <div>
                  <p className="text-xs text-[#a1a1aa]">Champion accuracy</p>
                  <p className="text-lg font-mono font-semibold text-[#ededed] mt-1">
                    {formatPercent(model.accuracy)}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-[#a1a1aa]">Drift threshold</p>
                  <p className="text-lg font-mono font-semibold text-[#ededed] mt-1">
                    {model.drift_threshold !== null
                      && model.drift_threshold !== undefined
                      && Number.isFinite(Number(model.drift_threshold))
                      ? Number(model.drift_threshold).toFixed(4)
                      : 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-[#a1a1aa]">Current version</p>
                  <p className="text-lg font-mono font-semibold text-[#ededed] mt-1">
                    {model.version ? `v${model.version}` : 'N/A'}
                  </p>
                </div>
              </div>
            </section>

            <DriftChart data={driftData} threshold={model.drift_threshold} />

            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <ModelVersions versions={versions} onRollback={requestRollback} />
              <RetrainingHistory events={retrainHistory} />
            </div>

            <AuditLog logs={auditLog} />
            <WebhookConfig
              modelId={model.model_id}
              initialUrl={model.retrain_webhook_url || ''}
            />
          </>
        ) : (
          <div className="bg-[#18181b] border border-white/10 rounded-xl p-6 text-center">
            <p className="text-sm text-[#ededed]">Model details are unavailable.</p>
            <p className="text-xs text-[#a1a1aa] mt-2">
              {error || 'Check the model ID and confirm that the backend is reachable.'}
            </p>
            <button
              type="button"
              onClick={refresh}
              disabled={loading}
              className="inline-flex items-center gap-2 mt-4 px-3 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-xs text-[#ededed] disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              Retry
            </button>
          </div>
        )}
      </div>

      <ConfirmModal
        isOpen={confirmRollback}
        title="Roll back model version?"
        message={`This will make version ${targetVersion || ''} the active champion version. This action changes the model currently served by DriftGuard.`}
        onConfirm={handleRollback}
        onCancel={() => {
          if (!rollingBack) {
            setConfirmRollback(false);
            setTargetVersion(null);
          }
        }}
        confirmColor="red"
      />
    </Layout>
  );
}

export default withAuth(ModelDetails);
