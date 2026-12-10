import axios from 'axios';
import {
  errorInterceptor,
  interceptor500,
  responseDataInterceptor,
} from '@redhat-cloud-services/frontend-components-utilities/interceptors';
import getEndpoints from '@redhat-cloud-services/integrations-client/v3/EndpointResourceV3GetEndpoints';
import type { EndpointPage } from '@redhat-cloud-services/integrations-client/v3/types';
import { APIFactory as apiFactory } from '@redhat-cloud-services/javascript-clients-shared/dist/utils';

export interface Integration {
  type: string;
  sub_type?: string;
}

const INTEGRATIONS_API_BASE = '/api/integrations/v3.0';

const axiosInstance = axios.create();
axiosInstance.interceptors.response.use(responseDataInterceptor);
axiosInstance.interceptors.response.use(null, interceptor500);
axiosInstance.interceptors.response.use(null, errorInterceptor);

const integrationsApi = apiFactory(INTEGRATIONS_API_BASE, { getEndpoints }, { axios: axiosInstance });

export const fetchIntegrations = async (): Promise<{
  counts: { [key: string]: number };
} | null> => {
  try {
    // responseDataInterceptor unwraps the axios response, so the result is EndpointPage at runtime
    const { data } = (await integrationsApi.getEndpoints({
      type: ['ansible', 'webhook', 'camel', 'pagerduty'],
    })) as unknown as EndpointPage;

    const validCamelSubTypes = ['teams', 'google_chat', 'slack', 'servicenow', 'splunk'];

    const counts: { [key: string]: number } = {
      ansible: 0,
      webhook: 0,
      pagerduty: 0,
      camel: 0,
      camel_google_chat: 0,
      camel_teams: 0,
      camel_slack: 0,
      camel_servicenow: 0,
      camel_splunk: 0,
    };

    counts.ansible = data.filter((integration: Integration) => integration.type === 'ansible').length;
    counts.webhook = data.filter((integration: Integration) => integration.type === 'webhook').length;
    counts.pagerduty = data.filter((integration: Integration) => integration.type === 'pagerduty').length;
    data.forEach((integration: Integration) => {
      if (integration.type === 'camel') {
        counts.camel++;
        if (integration.sub_type) {
          counts[integration.sub_type] = (counts[integration.sub_type] || 0) + 1;
        }
      }
    });

    const camelSubTypeCount = data.filter(
      (integration: Integration) => integration.type === 'camel' && validCamelSubTypes.includes(integration.sub_type ?? ''),
    ).length;
    counts.camel += camelSubTypeCount;

    return { counts };
  } catch (error) {
    console.error('Unable to get Integrations', error);
    return null;
  }
};
