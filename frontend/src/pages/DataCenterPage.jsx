import Layout from '../components/Layout';
import DataCenterManagementPanel from '../modules/dataCenter/DataCenterManagementPanel';

export default function DataCenterPage() {
  return (
    <Layout activeMenu="data-center-list">
      <DataCenterManagementPanel />
    </Layout>
  );
}
