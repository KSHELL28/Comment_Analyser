import { useQuery } from '@tanstack/react-query';
import { getDashboard } from '../services/api';

export function useDashboard(postId) {
  return useQuery({
    queryKey: ['dashboard', postId],
    queryFn: () => getDashboard(postId),
    enabled: !!postId,
  });
}
