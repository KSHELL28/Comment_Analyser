import { useQuery } from '@tanstack/react-query';
import { getComments } from '../services/api';

export function useComments(params) {
  return useQuery({
    queryKey: ['comments', params],
    queryFn: () => getComments(params),
    enabled: !!params.post_id,
  });
}
