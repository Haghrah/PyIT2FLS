#include <math.h>
#include <stdlib.h>

typedef struct {
    double value;
    double lower;
    double upper;
} Row;

typedef struct {
    long double total;
    long double correction;
} Sum;

typedef struct {
    Sum numerator;
    long double denominator;
} Totals;

typedef enum {
    KM, EKM, EIASC, WM
} Algorithm;

static int compare_rows(const void *first, const void *second)
{
    double a = ((const Row *)first)->value;
    double b = ((const Row *)second)->value;
    return (a > b) - (a < b);
}

static void add_term(Sum *sum, long double term)
{
    long double total = sum->total;
    long double updated = total + term;
    if (fabsl(total) >= fabsl(term)) {
        sum->correction += (total - updated) + term;
    } else {
        sum->correction += (term - updated) + total;
    }
    sum->total = updated;
}

static long double sum_value(Sum sum)
{
    return sum.total + sum.correction;
}

static void accumulate(Totals *totals, long double value, long double weight)
{
    add_term(&totals->numerator, value * weight);
    totals->denominator += weight;
}

static long double mean(Totals totals)
{
    return sum_value(totals.numerator) / totals.denominator;
}

static Totals split_totals(const Row *rows, int size, int count)
{
    Totals totals = {0};
    for (int i = 0; i < count; ++i) {
        accumulate(&totals, rows[i].value, rows[i].upper);
    }
    for (int i = count; i < size; ++i) {
        accumulate(&totals, rows[i].value, rows[i].lower);
    }
    return totals;
}

static int switch_count(const Row *rows, int size, long double estimate)
{
    /* Find the first value greater than the estimate. Both partitions keep
       at least one row, since either side of an exact tie is valid. */
    int start = 1;
    int stop = size - 1;
    while (start < stop) {
        int middle = start + (stop - start) / 2;
        if (rows[middle].value <= estimate) {
            start = middle + 1;
        } else {
            stop = middle;
        }
    }
    return start;
}

static long double minimum_residual(const Row *rows, int size, int index)
{
    long double pivot = rows[index].value;
    Sum residual = {0};
    for (int i = 0; i < index; ++i) {
        add_term(&residual, (rows[i].value - pivot) * rows[i].upper);
    }
    for (int i = index + 1; i < size; ++i) {
        add_term(&residual, (rows[i].value - pivot) * rows[i].lower);
    }
    return sum_value(residual);
}

static int checked_switch(const Row *rows, int size, int count)
{
    /* Centering at each switch boundary prevents a heavily weighted value
       from hiding the residual when the mean rounds to that value. */
    int start;
    int stop;
    if (count > 1 && minimum_residual(rows, size, count - 1) < 0) {
        start = 1;
        stop = count - 1;
    } else if (count < size - 1 && minimum_residual(rows, size, count) > 0) {
        start = count + 1;
        stop = size - 1;
    } else {
        return count;
    }
    while (start < stop) {
        int middle = start + (stop - start) / 2;
        if (minimum_residual(rows, size, middle) >= 0) {
            start = middle + 1;
        } else {
            stop = middle;
        }
    }
    return start;
}

static long double eiasc_minimum(const Row *rows, int size)
{
    Totals totals = split_totals(rows, size, 0);
    int count = 0;
    do {
        long double change = (long double)rows[count].upper - rows[count].lower;
        accumulate(&totals, rows[count].value, change);
        ++count;
    } while (count < size - 1 && mean(totals) > rows[count].value);
    int checked_count = checked_switch(rows, size, count);
    return mean(split_totals(rows, size, checked_count));
}

static long double km_minimum(const Row *rows, int size)
{
    Totals midpoint = {0};
    for (int i = 0; i < size; ++i) {
        long double weight = (long double)rows[i].lower + rows[i].upper;
        accumulate(&midpoint, rows[i].value, weight);
    }
    int count = switch_count(rows, size, mean(midpoint));
    for (int iteration = 0; iteration < size; ++iteration) {
        Totals totals = split_totals(rows, size, count);
        long double estimate = mean(totals);
        int updated_count = switch_count(rows, size, estimate);
        if (updated_count == count) {
            int checked_count = checked_switch(rows, size, count);
            if (checked_count != count) {
                totals = split_totals(rows, size, checked_count);
            }
            return mean(totals);
        }
        count = updated_count;
    }
    return eiasc_minimum(rows, size);
}

static long double ekm_minimum(const Row *rows, int size, int right)
{
    int count = right ? size - (int)(size / 1.7 + 0.5) : (int)(size / 2.4 + 0.5);
    if (count < 1) {
        count = 1;
    }
    Totals totals = split_totals(rows, size, count);
    for (int iteration = 0; iteration < size; ++iteration) {
        long double estimate = mean(totals);
        int updated_count = switch_count(rows, size, estimate);
        if (updated_count == count) {
            int checked_count = checked_switch(rows, size, count);
            return mean(split_totals(rows, size, checked_count));
        }

        int direction = updated_count > count ? 1 : -1;
        int start = direction > 0 ? count : updated_count;
        int stop = direction > 0 ? updated_count : count;
        Totals change = {0};
        for (int i = start; i < stop; ++i) {
            long double weight = (long double)rows[i].upper - rows[i].lower;
            accumulate(&change, rows[i].value, weight);
        }
        Totals updated = totals;
        add_term(&updated.numerator, direction * sum_value(change.numerator));
        updated.denominator += direction * change.denominator;
        /* Recompute when subtracting the changed rows loses precision. */
        if (updated.denominator < totals.denominator / 2
            || fabsl(sum_value(updated.numerator)) < fabsl(sum_value(totals.numerator)) / 2) {
            updated = split_totals(rows, size, updated_count);
        }
        totals = updated;
        count = updated_count;
    }
    return eiasc_minimum(rows, size);
}

static long double wm_minimum(const Row *rows, int size)
{
    Totals lower = {0};
    Totals upper = {0};
    long double first = rows[0].value;
    long double last = first;
    for (int i = 0; i < size; ++i) {
        long double value = rows[i].value;
        first = value < first ? value : first;
        last = value > last ? value : last;
        accumulate(&lower, value, rows[i].lower);
        accumulate(&upper, value, rows[i].upper);
    }
    if (lower.denominator == 0) {
        return first;
    }

    long double lower_mean = mean(lower);
    long double upper_mean = mean(upper);
    long double inner_bound = lower_mean < upper_mean ? lower_mean : upper_mean;
    long double left_distance = 0;
    long double right_distance = 0;
    for (int i = 0; i < size; ++i) {
        left_distance += (rows[i].value - first) * rows[i].lower;
        right_distance += (last - rows[i].value) * rows[i].upper;
    }
    left_distance /= lower.denominator;
    right_distance /= upper.denominator;
    long double ratio = lower.denominator / upper.denominator;
    long double denominator = ratio * left_distance + right_distance;
    if (denominator == 0) {
        return inner_bound;
    }

    long double correction = (1 - ratio) * left_distance * (right_distance / denominator);
    return inner_bound - correction / 2;
}

static void reduce(const double *data, int size, double *result, Algorithm algorithm)
{
    result[0] = 0;
    result[1] = 0;
    if (size <= 0) {
        return;
    }
    Row *rows = malloc((size_t)size * sizeof(*rows));
    if (rows == NULL) {
        result[0] = NAN;
        result[1] = NAN;
        return;
    }

    for (int endpoint = 0; endpoint < 2; ++endpoint) {
        /* Maximize the right endpoint by minimizing its negative. Each sort
           keeps the lower and upper weights attached to the original row. */
        int direction = endpoint == 0 ? 1 : -1;
        int count = 0;
        const double *interval = data;
        for (int i = 0; i < size; ++i, interval += 4) {
            if (interval[3] > 0) {
                rows[count++] = (Row){direction * interval[endpoint], interval[2], interval[3]};
            }
        }
        if (count == 0) {
            break;
        }
        if (algorithm != WM) {
            qsort(rows, (size_t)count, sizeof(*rows), compare_rows);
        }

        long double estimate = rows[0].value;
        if (count > 1) {
            switch (algorithm) {
                case KM:
                    estimate = km_minimum(rows, count);
                    break;
                case EKM:
                    estimate = ekm_minimum(rows, count, endpoint);
                    break;
                case EIASC:
                    estimate = eiasc_minimum(rows, count);
                    break;
                case WM:
                    estimate = wm_minimum(rows, count);
                    break;
            }
        }
        result[endpoint] = (double)(direction * estimate);
    }
    free(rows);
}

void KM_algorithm(const double *data, const double *params, int size, double *result)
{
    (void)params;
    reduce(data, size, result, KM);
}

void EKM_algorithm(const double *data, const double *params, int size, double *result)
{
    (void)params;
    reduce(data, size, result, EKM);
}

void EIASC_algorithm(const double *data, const double *params, int size, double *result)
{
    (void)params;
    reduce(data, size, result, EIASC);
}

void WM_algorithm(const double *data, const double *params, int size, double *result)
{
    (void)params;
    reduce(data, size, result, WM);
}
