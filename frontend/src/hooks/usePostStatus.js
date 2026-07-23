import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getPostStatus } from '../services/api';

export function usePostStatus(postId, options = {}) {
  const queryClient = useQueryClient();

  return useQuery({
    queryKey: ['postStatus', postId],
    queryFn: () => getPostStatus(postId),
    enabled: !!postId,
    refetchInterval: (query) => {
      const data = query.state.data;
      if (data?.status === 'done') {
        // Invalidate dependent queries when done
        queryClient.invalidateQueries({ queryKey: ['comments'] });
        queryClient.invalidateQueries({ queryKey: ['dashboard'] });
        return false; // Stop polling
      }
      return 2000; // Poll every 2 seconds
    },
    ...options,
  });
}
