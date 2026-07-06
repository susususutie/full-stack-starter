import { useCallback, useState } from 'react';
import { App as AntdApp } from 'antd';
import { dataCenterApi } from '../api/dataCenter';

export default function useCenterOptions() {
  const [centerOptions, setCenterOptions] = useState([]);
  const { message } = AntdApp.useApp();

  const loadCenterOptions = useCallback(async () => {
    try {
      const result = await dataCenterApi.list({ page: 1, perPage: 100 });
      setCenterOptions(
        (result.items || []).map((item) => ({
          value: item.id,
          label: item.name
        }))
      );
    } catch (error) {
      message.error(error.message || '加载数据中心选项失败');
    }
  }, [message]);

  return [centerOptions, loadCenterOptions];
}
